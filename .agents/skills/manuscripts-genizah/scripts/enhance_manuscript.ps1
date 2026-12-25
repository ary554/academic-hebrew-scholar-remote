<#
.SYNOPSIS
    Multi-Tradition Manuscript & Genizah Image Laboratory (v2.1).
    Runs 100% offline inside the Windows sandbox using inline C# + System.Drawing.

.DESCRIPTION
    Supports Ashkenazi (black iron-gall ink), Oriental/Genizah (brown sepia ink),
    Italian rubrication (red ink), faded palimpsests, multi-column pages, and marginalia:
    - Backward-compatible defaults: 01_enhanced_ink.png, 02_inverted_ink.png,
      03_ruled_overview.png, overlapping horizontal strips, and optional -CropPct zoom.
    - New capabilities:
      * -InkMode auto|brown|black|red|faded (default: auto)
      * -Channels  : saves 05_channel_R/G/B.png for palimpsest & faded-ink inspection
      * -Deskew    : auto-rotates -5..+5 deg via horizontal projection profile variance
      * -Binarize  : saves 06_binarized.png using Sauvola adaptive thresholding (integral images)
      * -Lines     : auto-segments text lines into lines\line_NNN_yYYYY-YYYY.png + 07_lines_overview.png
      * -Columns auto|1|2|3 : detects vertical white gutters (RTL: right column = col1)
      * -Margins   : crops top/bottom/right/left outer margins around the dense text block into margins\
#>
param(
    [Parameter(Mandatory = $true)]
    [string]$InputPath,

    [Parameter(Mandatory = $true)]
    [string]$OutputDir,

    [int]$Strips = 3,

    [string]$CropPct = "",

    [ValidateSet("auto", "brown", "black", "red", "faded")]
    [string]$InkMode = "auto",

    [switch]$Channels,
    [switch]$Deskew,
    [switch]$Binarize,
    [switch]$Lines,

    [ValidateSet("auto", "1", "2", "3")]
    [string]$Columns = "1",

    [switch]$Margins,

    [int]$GroupSize = 5,

    [switch]$SkipSingleLines
)

$ErrorActionPreference = "Stop"
Add-Type -AssemblyName System.Drawing

if (-not (Test-Path -LiteralPath $InputPath)) {
    throw "Input image not found: $InputPath"
}
New-Item -ItemType Directory -Force -Path $OutputDir | Out-Null

$csharpCode = @"
using System;
using System.Collections.Generic;
using System.Drawing;
using System.Drawing.Imaging;
using System.Drawing.Drawing2D;
using System.Runtime.InteropServices;

public static class ManuscriptLabV2
{
    public struct ColumnSpan { public int X0; public int X1; }
    public struct LineBand { public int Y0; public int Y1; }

    private static Bitmap Ensure24bpp(Bitmap src)
    {
        Bitmap work = new Bitmap(src.Width, src.Height, PixelFormat.Format24bppRgb);
        using (Graphics g = Graphics.FromImage(work))
        {
            g.DrawImage(src, 0, 0, src.Width, src.Height);
        }
        return work;
    }

    public static string DetectInkMode(Bitmap src)
    {
        Bitmap work = Ensure24bpp(src);
        try
        {
            int w = work.Width, h = work.Height;
            BitmapData data = work.LockBits(new Rectangle(0, 0, w, h), ImageLockMode.ReadOnly, PixelFormat.Format24bppRgb);
            int stride = data.Stride;
            byte[] buf = new byte[Math.Abs(stride) * h];
            Marshal.Copy(data.Scan0, buf, 0, buf.Length);
            work.UnlockBits(data);

            long sumR = 0, sumB = 0;
            long count = 0;
            int step = Math.Max(1, Math.Min(w, h) / 250);
            for (int y = 0; y < h; y += step)
            {
                int row = y * stride;
                for (int x = 0; x < w; x += step)
                {
                    int idx = row + x * 3;
                    sumB += buf[idx];
                    sumR += buf[idx + 2];
                    count++;
                }
            }
            double meanDiff = count > 0 ? (double)(sumR - sumB) / count : 0.0;
            return meanDiff > 15.0 ? "brown" : "black";
        }
        finally { work.Dispose(); }
    }

    public static byte[] ComputeGrayBuffer(Bitmap src, string mode)
    {
        Bitmap work = Ensure24bpp(src);
        try
        {
            int w = work.Width, h = work.Height;
            BitmapData data = work.LockBits(new Rectangle(0, 0, w, h), ImageLockMode.ReadOnly, PixelFormat.Format24bppRgb);
            int stride = data.Stride;
            byte[] buf = new byte[Math.Abs(stride) * h];
            Marshal.Copy(data.Scan0, buf, 0, buf.Length);
            work.UnlockBits(data);

            byte[] gray = new byte[w * h];
            for (int y = 0; y < h; y++)
            {
                int row = y * stride;
                int grow = y * w;
                for (int x = 0; x < w; x++)
                {
                    int idx = row + x * 3;
                    int b = buf[idx], gr = buf[idx + 1], r = buf[idx + 2];
                    int lum;
                    if (mode == "brown" || mode == "faded")
                        lum = (r * 15 + gr * 45 + b * 40) / 100;
                    else
                        lum = (r * 30 + gr * 59 + b * 11) / 100;
                    if (lum < 0) lum = 0;
                    if (lum > 255) lum = 255;
                    gray[grow + x] = (byte)lum;
                }
            }
            return gray;
        }
        finally { work.Dispose(); }
    }

    public static Bitmap EnhanceInk(Bitmap src, string mode, bool invert)
    {
        int w = src.Width, h = src.Height;
        byte[] gray = ComputeGrayBuffer(src, mode);
        byte[] outGray = new byte[w * h];

        if (mode == "faded")
        {
            // Local tile histogram stretch (64px tiles) blended with global stretch
            int tile = 64;
            int gx = (w + tile - 1) / tile;
            int gy = (h + tile - 1) / tile;
            byte[] tLow = new byte[gx * gy];
            byte[] tHigh = new byte[gx * gy];
            for (int ty = 0; ty < gy; ty++)
            {
                int y0 = ty * tile, y1 = Math.Min(h, y0 + tile);
                for (int tx = 0; tx < gx; tx++)
                {
                    int x0 = tx * tile, x1 = Math.Min(w, x0 + tile);
                    int[] hist = new int[256];
                    int cnt = 0;
                    for (int y = y0; y < y1; y++)
                    {
                        int grow = y * w;
                        for (int x = x0; x < x1; x++) { hist[gray[grow + x]]++; cnt++; }
                    }
                    int loT = (int)(cnt * 0.02), hiT = (int)(cnt * 0.98);
                    int c = 0, lo = 0, hi = 255;
                    for (int i = 0; i < 256; i++) { c += hist[i]; if (c >= loT) { lo = i; break; } }
                    c = 0;
                    for (int i = 0; i < 256; i++) { c += hist[i]; if (c >= hiT) { hi = i; break; } }
                    if (hi <= lo + 12) { lo = Math.Max(0, lo - 10); hi = Math.Min(255, hi + 10); }
                    tLow[ty * gx + tx] = (byte)lo;
                    tHigh[ty * gx + tx] = (byte)hi;
                }
            }
            for (int y = 0; y < h; y++)
            {
                double fy = (y - tile * 0.5) / tile;
                int ty0 = Math.Max(0, Math.Min(gy - 1, (int)Math.Floor(fy)));
                int ty1 = Math.Max(0, Math.Min(gy - 1, ty0 + 1));
                double wy = Math.Max(0.0, Math.Min(1.0, fy - ty0));
                int grow = y * w;
                for (int x = 0; x < w; x++)
                {
                    double fx = (x - tile * 0.5) / tile;
                    int tx0 = Math.Max(0, Math.Min(gx - 1, (int)Math.Floor(fx)));
                    int tx1 = Math.Max(0, Math.Min(gx - 1, tx0 + 1));
                    double wx = Math.Max(0.0, Math.Min(1.0, fx - tx0));

                    double lo = (1 - wy) * ((1 - wx) * tLow[ty0 * gx + tx0] + wx * tLow[ty0 * gx + tx1])
                              + wy * ((1 - wx) * tLow[ty1 * gx + tx0] + wx * tLow[ty1 * gx + tx1]);
                    double hi = (1 - wy) * ((1 - wx) * tHigh[ty0 * gx + tx0] + wx * tHigh[ty0 * gx + tx1])
                              + wy * ((1 - wx) * tHigh[ty1 * gx + tx0] + wx * tHigh[ty1 * gx + tx1]);
                    double norm = (gray[grow + x] - lo) / Math.Max(15.0, hi - lo);
                    norm = Math.Max(0.0, Math.Min(1.0, norm));
                    double curved = norm < 0.5 ? 0.5 * Math.Pow(2.0 * norm, 1.45) : 1.0 - 0.5 * Math.Pow(2.0 * (1.0 - norm), 1.25);
                    int v = (int)Math.Round(curved * 255.0);
                    if (invert) v = 255 - v;
                    outGray[grow + x] = (byte)Math.Max(0, Math.Min(255, v));
                }
            }
        }
        else
        {
            int[] hist = new int[256];
            for (int i = 0; i < gray.Length; i++) hist[gray[i]]++;
            int total = gray.Length;
            double loPct = (mode == "black") ? 0.015 : 0.01;
            double hiPct = (mode == "black") ? 0.975 : 0.985;
            int lowT = (int)(total * loPct), highT = (int)(total * hiPct);
            int cum = 0, low = 0, high = 255;
            for (int i = 0; i < 256; i++) { cum += hist[i]; if (cum >= lowT) { low = i; break; } }
            cum = 0;
            for (int i = 0; i < 256; i++) { cum += hist[i]; if (cum >= highT) { high = i; break; } }
            if (high <= low + 5) { low = 0; high = 255; }

            byte[] lut = new byte[256];
            double range = high - low;
            double darkGamma = (mode == "black") ? 1.32 : 1.22;
            for (int i = 0; i < 256; i++)
            {
                double norm = Math.Max(0.0, Math.Min(1.0, (i - low) / range));
                double curved = norm < 0.5
                    ? 0.5 * Math.Pow(2.0 * norm, darkGamma)
                    : 1.0 - 0.5 * Math.Pow(2.0 * (1.0 - norm), 1.15);
                int val = (int)Math.Round(curved * 255.0);
                if (invert) val = 255 - val;
                lut[i] = (byte)Math.Max(0, Math.Min(255, val));
            }
            for (int i = 0; i < gray.Length; i++) outGray[i] = lut[gray[i]];
        }

        return GrayToBitmap(outGray, w, h);
    }

    public static Bitmap ExtractRedInk(Bitmap src)
    {
        Bitmap work = Ensure24bpp(src);
        try
        {
            int w = work.Width, h = work.Height;
            BitmapData data = work.LockBits(new Rectangle(0, 0, w, h), ImageLockMode.ReadOnly, PixelFormat.Format24bppRgb);
            int stride = data.Stride;
            byte[] buf = new byte[Math.Abs(stride) * h];
            Marshal.Copy(data.Scan0, buf, 0, buf.Length);
            work.UnlockBits(data);

            byte[] redMap = new byte[w * h];
            for (int y = 0; y < h; y++)
            {
                int row = y * stride, grow = y * w;
                for (int x = 0; x < w; x++)
                {
                    int idx = row + x * 3;
                    int b = buf[idx], gr = buf[idx + 1], r = buf[idx + 2];
                    int score = r - (gr + b) / 2;
                    int v = 255 - Math.Max(0, Math.Min(255, score * 3));
                    redMap[grow + x] = (byte)v;
                }
            }
            return GrayToBitmap(redMap, w, h);
        }
        finally { work.Dispose(); }
    }

    public static Bitmap ExtractChannel(Bitmap src, int chIndex) // 0=B, 1=G, 2=R
    {
        Bitmap work = Ensure24bpp(src);
        try
        {
            int w = work.Width, h = work.Height;
            BitmapData data = work.LockBits(new Rectangle(0, 0, w, h), ImageLockMode.ReadOnly, PixelFormat.Format24bppRgb);
            int stride = data.Stride;
            byte[] buf = new byte[Math.Abs(stride) * h];
            Marshal.Copy(data.Scan0, buf, 0, buf.Length);
            work.UnlockBits(data);

            byte[] ch = new byte[w * h];
            for (int y = 0; y < h; y++)
            {
                int row = y * stride, grow = y * w;
                for (int x = 0; x < w; x++) ch[grow + x] = buf[row + x * 3 + chIndex];
            }
            return GrayToBitmap(ch, w, h);
        }
        finally { work.Dispose(); }
    }

    // Sauvola adaptive thresholding using integral images (O(W*H) regardless of window size)
    public static byte[] SauvolaBinarizeBuffer(Bitmap src, string mode)
    {
        int w = src.Width, h = src.Height;
        byte[] gray = ComputeGrayBuffer(src, mode);
        int win = Math.Max(15, Math.Min(51, (w / 40) | 1));
        int half = win / 2;
        double k = 0.2;
        double R = 128.0;

        double[] sum = new double[(w + 1) * (h + 1)];
        double[] sumSq = new double[(w + 1) * (h + 1)];
        int sw = w + 1;

        for (int y = 1; y <= h; y++)
        {
            double rowS = 0, rowSq = 0;
            int grow = (y - 1) * w;
            int cur = y * sw, prev = (y - 1) * sw;
            for (int x = 1; x <= w; x++)
            {
                double v = gray[grow + (x - 1)];
                rowS += v;
                rowSq += v * v;
                sum[cur + x] = sum[prev + x] + rowS;
                sumSq[cur + x] = sumSq[prev + x] + rowSq;
            }
        }

        byte[] bin = new byte[w * h];
        for (int y = 0; y < h; y++)
        {
            int y0 = Math.Max(0, y - half);
            int y1 = Math.Min(h - 1, y + half);
            int grow = y * w;
            for (int x = 0; x < w; x++)
            {
                int x0 = Math.Max(0, x - half);
                int x1 = Math.Min(w - 1, x + half);
                int area = (x1 - x0 + 1) * (y1 - y0 + 1);
                double s = sum[(y1 + 1) * sw + (x1 + 1)] - sum[y0 * sw + (x1 + 1)] - sum[(y1 + 1) * sw + x0] + sum[y0 * sw + x0];
                double sq = sumSq[(y1 + 1) * sw + (x1 + 1)] - sumSq[y0 * sw + (x1 + 1)] - sumSq[(y1 + 1) * sw + x0] + sumSq[y0 * sw + x0];
                double mean = s / area;
                double variance = Math.Max(0.0, (sq / area) - mean * mean);
                double std = Math.Sqrt(variance);
                double thresh = mean * (1.0 + k * ((std / R) - 1.0));
                // Also require meaningful darkness below local mean to suppress empty parchment noise
                bool isInk = (gray[grow + x] < thresh) && (mean - gray[grow + x] > 14.0);
                bin[grow + x] = isInk ? (byte)0 : (byte)255;
            }
        }
        return bin;
    }

    public static Bitmap GrayToBitmap(byte[] gray, int w, int h)
    {
        Bitmap dst = new Bitmap(w, h, PixelFormat.Format24bppRgb);
        BitmapData data = dst.LockBits(new Rectangle(0, 0, w, h), ImageLockMode.WriteOnly, PixelFormat.Format24bppRgb);
        int stride = data.Stride;
        byte[] buf = new byte[Math.Abs(stride) * h];
        for (int y = 0; y < h; y++)
        {
            int row = y * stride, grow = y * w;
            for (int x = 0; x < w; x++)
            {
                byte v = gray[grow + x];
                int idx = row + x * 3;
                buf[idx] = v; buf[idx + 1] = v; buf[idx + 2] = v;
            }
        }
        Marshal.Copy(buf, 0, data.Scan0, buf.Length);
        dst.UnlockBits(data);
        return dst;
    }

    public static double EstimateDeskewAngle(byte[] bin, int w, int h)
    {
        // Downsample ink points for fast, accurate projection-profile variance over -5..+5 deg (step 0.25)
        int step = Math.Max(1, Math.Min(w, h) / 450);
        List<int> px = new List<int>();
        List<int> py = new List<int>();
        for (int y = 0; y < h; y += step)
        {
            int grow = y * w;
            for (int x = 0; x < w; x += step)
            {
                if (bin[grow + x] == 0) { px.Add(x); py.Add(y); }
            }
        }
        if (px.Count < 50) return 0.0;

        double cx = w * 0.5, cy = h * 0.5;
        double bestAngle = 0.0;
        double bestVar = -1.0;
        int bins = (h / step) + 40;
        int offset = 20;

        for (double deg = -5.0; deg <= 5.001; deg += 0.25)
        {
            double rad = deg * Math.PI / 180.0;
            double sinA = Math.Sin(rad), cosA = Math.Cos(rad);
            int[] proj = new int[bins];
            for (int i = 0; i < px.Count; i++)
            {
                double dx = px[i] - cx, dy = py[i] - cy;
                double ry = dx * sinA + dy * cosA + cy;
                int b = (int)Math.Round(ry / step) + offset;
                if (b >= 0 && b < bins) proj[b]++;
            }
            double mean = (double)px.Count / bins;
            double var = 0.0;
            for (int i = 0; i < bins; i++) { double d = proj[i] - mean; var += d * d; }
            if (var > bestVar) { bestVar = var; bestAngle = deg; }
        }
        return bestAngle;
    }

    public static Bitmap RotateImage(Bitmap src, double angleDeg)
    {
        if (Math.Abs(angleDeg) < 0.1) return new Bitmap(src);
        int w = src.Width, h = src.Height;
        Bitmap dst = new Bitmap(w, h, PixelFormat.Format24bppRgb);
        using (Graphics g = Graphics.FromImage(dst))
        {
            g.Clear(Color.White);
            g.InterpolationMode = InterpolationMode.HighQualityBicubic;
            g.SmoothingMode = SmoothingMode.HighQuality;
            g.TranslateTransform(w * 0.5f, h * 0.5f);
            g.RotateTransform((float)angleDeg);
            g.TranslateTransform(-w * 0.5f, -h * 0.5f);
            g.DrawImage(src, 0, 0, w, h);
        }
        return dst;
    }

    // Detects vertical white gutters in middle 60% of page. Returns columns in RTL order (rightmost = col1).
    public static ColumnSpan[] DetectColumns(byte[] bin, int w, int h, string colMode)
    {
        if (colMode == "1") return new[] { new ColumnSpan { X0 = 0, X1 = w } };
        if (colMode == "2")
        {
            int mid = w / 2;
            return new[] { new ColumnSpan { X0 = mid, X1 = w }, new ColumnSpan { X0 = 0, X1 = mid } };
        }
        if (colMode == "3")
        {
            int t1 = w / 3, t2 = (2 * w) / 3;
            return new[] {
                new ColumnSpan { X0 = t2, X1 = w },
                new ColumnSpan { X0 = t1, X1 = t2 },
                new ColumnSpan { X0 = 0, X1 = t1 }
            };
        }

        // auto mode
        int[] vproj = new int[w];
        int maxV = 0;
        for (int y = 0; y < h; y++)
        {
            int grow = y * w;
            for (int x = 0; x < w; x++) if (bin[grow + x] == 0) vproj[x]++;
        }
        for (int x = 0; x < w; x++) if (vproj[x] > maxV) maxV = vproj[x];
        if (maxV == 0) return new[] { new ColumnSpan { X0 = 0, X1 = w } };

        int searchStart = (int)(w * 0.20);
        int searchEnd = (int)(w * 0.80);
        int minGutterW = Math.Max(8, (int)(w * 0.03));
        double lowThresh = Math.Max(2.0, maxV * 0.01);

        List<int> splitXs = new List<int>();
        int runStart = -1;
        for (int x = searchStart; x <= searchEnd; x++)
        {
            bool isWhite = (x < searchEnd) && (vproj[x] <= lowThresh);
            if (isWhite && runStart < 0) runStart = x;
            else if (!isWhite && runStart >= 0)
            {
                int runLen = x - runStart;
                if (runLen >= minGutterW)
                {
                    int mid = (runStart + x) / 2;
                    // Verify there is actual ink on both sides of the gutter
                    int leftInk = 0, rightInk = 0;
                    for (int lx = Math.Max(0, runStart - 80); lx < runStart; lx++) leftInk += vproj[lx];
                    for (int rx = x; rx < Math.Min(w, x + 80); rx++) rightInk += vproj[rx];
                    if (leftInk > 40 && rightInk > 40) splitXs.Add(mid);
                }
                runStart = -1;
            }
        }

        if (splitXs.Count == 0) return new[] { new ColumnSpan { X0 = 0, X1 = w } };

        // Build left-to-right spans, then reverse for Hebrew RTL (rightmost column = col1)
        List<ColumnSpan> spans = new List<ColumnSpan>();
        int prev = 0;
        foreach (int sx in splitXs)
        {
            spans.Add(new ColumnSpan { X0 = prev, X1 = sx });
            prev = sx;
        }
        spans.Add(new ColumnSpan { X0 = prev, X1 = w });
        spans.Reverse();
        return spans.ToArray();
    }

    public static LineBand[] SegmentLines(byte[] bin, int w, int h, int x0, int x1)
    {
        int[] hproj = new int[h];
        int maxH = 0;
        for (int y = 0; y < h; y++)
        {
            int grow = y * w;
            int cnt = 0;
            for (int x = x0; x < x1; x++) if (bin[grow + x] == 0) cnt++;
            hproj[y] = cnt;
            if (cnt > maxH) maxH = cnt;
        }
        if (maxH == 0) return new LineBand[0];

        // Light moving average smoothing (radius ~ 3-6px)
        int rad = Math.Max(2, Math.Min(7, h / 320));
        double[] smooth = new double[h];
        double maxS = 0;
        for (int y = 0; y < h; y++)
        {
            int ya = Math.Max(0, y - rad), yb = Math.Min(h - 1, y + rad);
            double s = 0;
            for (int k = ya; k <= yb; k++) s += hproj[k];
            smooth[y] = s / (yb - ya + 1);
            if (smooth[y] > maxS) maxS = smooth[y];
        }

        double thresh = Math.Max(1.5, maxS * 0.02);
        List<LineBand> rawBands = new List<LineBand>();
        int start = -1;
        for (int y = 0; y <= h; y++)
        {
            bool hasInk = (y < h) && (smooth[y] > thresh);
            if (hasInk && start < 0) start = y;
            else if (!hasInk && start >= 0)
            {
                if (y - start >= 5) rawBands.Add(new LineBand { Y0 = start, Y1 = y });
                start = -1;
            }
        }
        if (rawBands.Count == 0) return new LineBand[0];

        // Compute median band height
        List<int> heights = new List<int>();
        foreach (var b in rawBands) heights.Add(b.Y1 - b.Y0);
        heights.Sort();
        int medH = Math.Max(8, heights[heights.Count / 2]);

        // Merge bands closer than 25% of median band height
        int mergeGap = Math.Max(2, (int)Math.Round(medH * 0.25));
        List<LineBand> merged = new List<LineBand>();
        foreach (var b in rawBands)
        {
            if (merged.Count > 0 && (b.Y0 - merged[merged.Count - 1].Y1) < mergeGap)
            {
                var last = merged[merged.Count - 1];
                last.Y1 = b.Y1;
                merged[merged.Count - 1] = last;
            }
            else merged.Add(b);
        }

        // Filter out tiny stray noise bands (< 25% median height) and apply 35% padding
        int pad = Math.Max(4, (int)Math.Round(medH * 0.35));
        List<LineBand> finalBands = new List<LineBand>();
        foreach (var b in merged)
        {
            if ((b.Y1 - b.Y0) < Math.Max(5, medH * 0.25)) continue;
            finalBands.Add(new LineBand
            {
                Y0 = Math.Max(0, b.Y0 - pad),
                Y1 = Math.Min(h, b.Y1 + pad)
            });
        }
        return finalBands.ToArray();
    }

    public static Rectangle DetectMainTextBox(byte[] bin, int w, int h)
    {
        int[] vproj = new int[w];
        int[] hproj = new int[h];
        for (int y = 0; y < h; y++)
        {
            int grow = y * w;
            for (int x = 0; x < w; x++)
            {
                if (bin[grow + x] == 0) { vproj[x]++; hproj[y]++; }
            }
        }
        int maxV = 0, maxH = 0;
        for (int x = 0; x < w; x++) if (vproj[x] > maxV) maxV = vproj[x];
        for (int y = 0; y < h; y++) if (hproj[y] > maxH) maxH = hproj[y];
        int x0 = 0, x1 = w - 1, y0 = 0, y1 = h - 1;
        int vt = Math.Max(2, maxV / 15), ht = Math.Max(2, maxH / 15);
        for (int x = 0; x < w; x++) if (vproj[x] >= vt) { x0 = x; break; }
        for (int x = w - 1; x >= 0; x--) if (vproj[x] >= vt) { x1 = x; break; }
        for (int y = 0; y < h; y++) if (hproj[y] >= ht) { y0 = y; break; }
        for (int y = h - 1; y >= 0; y--) if (hproj[y] >= ht) { y1 = y; break; }
        return new Rectangle(x0, y0, Math.Max(1, x1 - x0), Math.Max(1, y1 - y0));
    }

    public static Bitmap DrawRuledGrid(Bitmap src)
    {
        int margin = Math.Max(56, src.Width / 22);
        int outW = src.Width + margin * 2, outH = src.Height;
        Bitmap ruled = new Bitmap(outW, outH, PixelFormat.Format24bppRgb);
        using (Graphics g = Graphics.FromImage(ruled))
        {
            g.Clear(Color.FromArgb(248, 246, 240));
            g.DrawImage(src, margin, 0, src.Width, src.Height);
            float fontSize = Math.Max(10f, Math.Min(22f, outH / 85f));
            using (Font font = new Font("Arial", fontSize, FontStyle.Bold, GraphicsUnit.Pixel))
            using (Pen majorPen = new Pen(Color.FromArgb(115, 190, 30, 30), 1.5f))
            using (Pen minorPen = new Pen(Color.FromArgb(75, 40, 90, 180), 1.0f))
            using (Brush textBrush = new SolidBrush(Color.FromArgb(180, 20, 20)))
            {
                minorPen.DashStyle = DashStyle.Dot;
                for (int pct = 2; pct <= 98; pct += 2)
                {
                    int y = (int)Math.Round(outH * (pct / 100.0));
                    bool isMajor = (pct % 5 == 0);
                    g.DrawLine(isMajor ? majorPen : minorPen, margin - 8, y, outW - margin + 8, y);
                    if (isMajor)
                    {
                        string label = pct.ToString() + "%";
                        g.DrawString(label, font, textBrush, 4, Math.Max(0, y - fontSize * 0.6f));
                        g.DrawString(label, font, textBrush, outW - margin + 10, Math.Max(0, y - fontSize * 0.6f));
                    }
                }
            }
        }
        return ruled;
    }

    public static Bitmap DrawLinesOverview(Bitmap src, ColumnSpan[] cols, LineBand[][] colLines)
    {
        Bitmap ov = Ensure24bpp(src);
        using (Graphics g = Graphics.FromImage(ov))
        using (Pen boxPen = new Pen(Color.FromArgb(185, 210, 25, 25), 2.0f))
        using (Pen colPen = new Pen(Color.FromArgb(170, 20, 90, 200), 2.5f))
        using (Font font = new Font("Arial", Math.Max(14f, src.Height / 75f), FontStyle.Bold, GraphicsUnit.Pixel))
        using (Brush bgBrush = new SolidBrush(Color.FromArgb(200, 255, 255, 255)))
        using (Brush txtBrush = new SolidBrush(Color.FromArgb(220, 190, 15, 15)))
        {
            colPen.DashStyle = DashStyle.Dash;
            for (int c = 0; c < cols.Length; c++)
            {
                if (cols.Length > 1)
                {
                    g.DrawRectangle(colPen, cols[c].X0 + 2, 2, Math.Max(1, cols[c].X1 - cols[c].X0 - 4), src.Height - 4);
                }
                for (int i = 0; i < colLines[c].Length; i++)
                {
                    var b = colLines[c][i];
                    int rw = Math.Max(1, cols[c].X1 - cols[c].X0 - 6);
                    int rh = Math.Max(1, b.Y1 - b.Y0);
                    g.DrawRectangle(boxPen, cols[c].X0 + 3, b.Y0, rw, rh);
                    string lbl = cols.Length > 1 ? string.Format("C{0}:{1}", c + 1, i + 1) : (i + 1).ToString();
                    SizeF sz = g.MeasureString(lbl, font);
                    float lx = Math.Max(2, cols[c].X1 - sz.Width - 6);
                    g.FillRectangle(bgBrush, lx, b.Y0 + 1, sz.Width + 2, sz.Height);
                    g.DrawString(lbl, font, txtBrush, lx + 1, b.Y0 + 1);
                }
            }
        }
        return ov;
    }

    public static Bitmap CropAndScale(Bitmap src, Rectangle cropRect, double scale)
    {
        int outW = Math.Max(1, (int)Math.Round(cropRect.Width * scale));
        int outH = Math.Max(1, (int)Math.Round(cropRect.Height * scale));
        Bitmap dst = new Bitmap(outW, outH, PixelFormat.Format24bppRgb);
        using (Graphics g = Graphics.FromImage(dst))
        {
            g.InterpolationMode = InterpolationMode.HighQualityBicubic;
            g.PixelOffsetMode = PixelOffsetMode.HighQuality;
            g.SmoothingMode = SmoothingMode.HighQuality;
            g.DrawImage(src, new Rectangle(0, 0, outW, outH), cropRect, GraphicsUnit.Pixel);
        }
        return dst;
    }
}
"@

if (-not ("ManuscriptLabV2" -as [type])) {
    Add-Type -TypeDefinition $csharpCode -ReferencedAssemblies System.Drawing
}

$rawBmp = [System.Drawing.Bitmap]::FromFile($InputPath)
$workBmp = $rawBmp
$disposedWork = $false
try {
    $resolvedMode = if ($InkMode -eq "auto") { [ManuscriptLabV2]::DetectInkMode($rawBmp) } else { $InkMode }
    Write-Output "Source dimensions: $($rawBmp.Width)x$($rawBmp.Height) | InkMode: $resolvedMode"

    # Optional Deskew first so all subsequent stages use the deskewed page
    if ($Deskew) {
        $preBin = [ManuscriptLabV2]::SauvolaBinarizeBuffer($rawBmp, $resolvedMode)
        $angle = [ManuscriptLabV2]::EstimateDeskewAngle($preBin, $rawBmp.Width, $rawBmp.Height)
        Write-Output ("Deskew angle: {0:F2}" -f $angle)
        $workBmp = [ManuscriptLabV2]::RotateImage($rawBmp, $angle)
        $disposedWork = $true
    }

    $w = $workBmp.Width
    $h = $workBmp.Height

    # 1. Enhanced Ink Contrast (backward-compatible)
    $enhMode = if ($resolvedMode -eq "red") { "black" } else { $resolvedMode }
    $enhanced = [ManuscriptLabV2]::EnhanceInk($workBmp, $enhMode, $false)
    $enhancedPath = Join-Path $OutputDir "01_enhanced_ink.png"
    $enhanced.Save($enhancedPath, [System.Drawing.Imaging.ImageFormat]::Png)
    Write-Output "Saved: $enhancedPath"

    # 2. Inverted Ink View (backward-compatible)
    $inverted = [ManuscriptLabV2]::EnhanceInk($workBmp, $enhMode, $true)
    $invertedPath = Join-Path $OutputDir "02_inverted_ink.png"
    $inverted.Save($invertedPath, [System.Drawing.Imaging.ImageFormat]::Png)
    $inverted.Dispose()
    Write-Output "Saved: $invertedPath"

    # 3. Ruled Grid Overview (backward-compatible)
    $ruled = [ManuscriptLabV2]::DrawRuledGrid($enhanced)
    $ruledPath = Join-Path $OutputDir "03_ruled_overview.png"
    $ruled.Save($ruledPath, [System.Drawing.Imaging.ImageFormat]::Png)
    $ruled.Dispose()
    Write-Output "Saved: $ruledPath"

    # 4. Red Ink / Rubrication view (when -InkMode red)
    if ($InkMode -eq "red") {
        $redBmp = [ManuscriptLabV2]::ExtractRedInk($workBmp)
        $redPath = Join-Path $OutputDir "04_red_ink.png"
        $redBmp.Save($redPath, [System.Drawing.Imaging.ImageFormat]::Png)
        $redBmp.Dispose()
        Write-Output "Saved: $redPath"
    }

    # 5. Individual RGB Channels (when -Channels)
    if ($Channels) {
        foreach ($pair in @(@(2, "05_channel_R.png"), @(1, "05_channel_G.png"), @(0, "05_channel_B.png"))) {
            $cb = [ManuscriptLabV2]::ExtractChannel($workBmp, $pair[0])
            $cp = Join-Path $OutputDir $pair[1]
            $cb.Save($cp, [System.Drawing.Imaging.ImageFormat]::Png)
            $cb.Dispose()
            Write-Output "Saved: $cp"
        }
    }

    # Compute Sauvola binarization when needed for -Binarize, -Lines, -Columns auto/2/3, or -Margins
    $needBin = $Binarize -or $Lines -or ($Columns -ne "1") -or $Margins
    $binBuf = $null
    if ($needBin) {
        $binBuf = [ManuscriptLabV2]::SauvolaBinarizeBuffer($workBmp, $enhMode)
        if ($Binarize) {
            $binBmp = [ManuscriptLabV2]::GrayToBitmap($binBuf, $w, $h)
            $binPath = Join-Path $OutputDir "06_binarized.png"
            $binBmp.Save($binPath, [System.Drawing.Imaging.ImageFormat]::Png)
            $binBmp.Dispose()
            Write-Output "Saved: $binPath"
        }
    }

    # Columns & Line Segmentation
    if ($Lines -or ($Columns -ne "1")) {
        $cols = [ManuscriptLabV2]::DetectColumns($binBuf, $w, $h, $Columns)
        $colDesc = ($cols | ForEach-Object { "[$($_.X0)-$($_.X1)]" }) -join ", "
        Write-Output "Detected $($cols.Length) column(s) (RTL order): $colDesc"

        if ($Lines) {
            $linesRoot = Join-Path $OutputDir "lines"
            New-Item -ItemType Directory -Force -Path $linesRoot | Out-Null
            $allColLines = New-Object 'ManuscriptLabV2+LineBand[][]' $cols.Length
            $totalLines = 0

            for ($c = 0; $c -lt $cols.Length; $c++) {
                $col = $cols[$c]
                $bands = [ManuscriptLabV2]::SegmentLines($binBuf, $w, $h, $col.X0, $col.X1)
                $allColLines[$c] = $bands
                $totalLines += $bands.Length
                $colDir = if ($cols.Length -gt 1) { Join-Path $linesRoot ("col" + ($c + 1)) } else { $linesRoot }
                New-Item -ItemType Directory -Force -Path $colDir | Out-Null

                Write-Output "Column $($c + 1): Detected $($bands.Length) lines"
                $colW = $col.X1 - $col.X0
                $scale = if ($colW -lt 1400) { 2.0 } else { 1.0 }
                if (-not $SkipSingleLines) {
                    for ($i = 0; $i -lt $bands.Length; $i++) {
                        $b = $bands[$i]
                        $rect = New-Object System.Drawing.Rectangle($col.X0, $b.Y0, $colW, ($b.Y1 - $b.Y0))
                        $lbmp = [ManuscriptLabV2]::CropAndScale($enhanced, $rect, $scale)
                        $lname = ("line_{0:D3}_y{1:D4}-{2:D4}.png" -f ($i + 1), $b.Y0, $b.Y1)
                        $lbmp.Save((Join-Path $colDir $lname), [System.Drawing.Imaging.ImageFormat]::Png)
                        $lbmp.Dispose()
                    }
                }
                if ($GroupSize -gt 0 -and $bands.Length -gt 0) {
                    $grpRoot = Join-Path $OutputDir "line_groups"
                    $grpDir = if ($cols.Length -gt 1) { Join-Path $grpRoot ("col" + ($c + 1)) } else { $grpRoot }
                    New-Item -ItemType Directory -Force -Path $grpDir | Out-Null
                    $gutter = 56
                    $font = New-Object System.Drawing.Font("Arial", 16, [System.Drawing.FontStyle]::Bold)
                    $redBrush = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(200, 0, 0))
                    $sepPen = New-Object System.Drawing.Pen([System.Drawing.Color]::FromArgb(210, 210, 210), 1)
                    try {
                        $gi = 0
                        for ($si = 0; $si -lt $bands.Length; $si += $GroupSize) {
                            $gi++
                            $ei = [Math]::Min($bands.Length, $si + $GroupSize)
                            $gy0 = $bands[$si].Y0
                            $gy1 = $bands[$ei - 1].Y1
                            $gRect = New-Object System.Drawing.Rectangle($col.X0, $gy0, $colW, ($gy1 - $gy0))
                            $gScale = if ($colW -lt 1400) { 1.5 } else { 1.0 }
                            $crop = [ManuscriptLabV2]::CropAndScale($enhanced, $gRect, $gScale)
                            $canvas = New-Object System.Drawing.Bitmap(($crop.Width + $gutter), $crop.Height)
                            $g2 = [System.Drawing.Graphics]::FromImage($canvas)
                            try {
                                $g2.Clear([System.Drawing.Color]::White)
                                $g2.DrawImage($crop, 0, 0)
                                $g2.DrawLine($sepPen, $crop.Width, 0, $crop.Width, $crop.Height)
                                for ($li = $si; $li -lt $ei; $li++) {
                                    $midY = [int][Math]::Round((($bands[$li].Y0 + $bands[$li].Y1) / 2.0 - $gy0) * $gScale) - 10
                                    if ($midY -lt 2) { $midY = 2 }
                                    $g2.DrawString([string]($li + 1), $font, $redBrush, [float]($crop.Width + 8), [float]$midY)
                                }
                            } finally {
                                $g2.Dispose()
                                $crop.Dispose()
                            }
                            $gname = ("group_{0:D2}_L{1:D2}-{2:D2}.png" -f $gi, ($si + 1), $ei)
                            $canvas.Save((Join-Path $grpDir $gname), [System.Drawing.Imaging.ImageFormat]::Png)
                            $canvas.Dispose()
                        }
                    } finally {
                        $font.Dispose()
                        $redBrush.Dispose()
                        $sepPen.Dispose()
                    }
                    Write-Output "Column $($c + 1): Saved $gi numbered line-group strips ($GroupSize lines/strip) in $grpDir"
                }
            }
            Write-Output "Detected $totalLines lines total"
            $ov = [ManuscriptLabV2]::DrawLinesOverview($enhanced, $cols, $allColLines)
            $ovPath = Join-Path $OutputDir "07_lines_overview.png"
            $ov.Save($ovPath, [System.Drawing.Imaging.ImageFormat]::Png)
            $ov.Dispose()
            Write-Output "Saved: $ovPath"
        }
    }

    # Outer Margins Crop (Masorah / Glosses)
    if ($Margins) {
        $box = [ManuscriptLabV2]::DetectMainTextBox($binBuf, $w, $h)
        $mDir = Join-Path $OutputDir "margins"
        New-Item -ItemType Directory -Force -Path $mDir | Out-Null
        $marginRects = @{
            "margin_top.png"    = New-Object System.Drawing.Rectangle(0, 0, $w, [Math]::Max(20, $box.Top))
            "margin_bottom.png" = New-Object System.Drawing.Rectangle(0, $box.Bottom, $w, [Math]::Max(20, $h - $box.Bottom))
            "margin_right.png"  = New-Object System.Drawing.Rectangle($box.Right, 0, [Math]::Max(20, $w - $box.Right), $h)
            "margin_left.png"   = New-Object System.Drawing.Rectangle(0, 0, [Math]::Max(20, $box.Left), $h)
        }
        foreach ($kv in $marginRects.GetEnumerator()) {
            $r = $kv.Value
            if ($r.Width -ge 20 -and $r.Height -ge 20 -and $r.X -lt $w -and $r.Y -lt $h) {
                $cw = [Math]::Min($r.Width, $w - $r.X)
                $ch = [Math]::Min($r.Height, $h - $r.Y)
                $cr = New-Object System.Drawing.Rectangle($r.X, $r.Y, $cw, $ch)
                $mb = [ManuscriptLabV2]::CropAndScale($enhanced, $cr, 1.5)
                $mp = Join-Path $mDir $kv.Key
                $mb.Save($mp, [System.Drawing.Imaging.ImageFormat]::Png)
                $mb.Dispose()
                Write-Output "Saved: $mp"
            }
        }
    }

    # Overlapping Horizontal Strips (backward-compatible)
    if ($Strips -gt 1) {
        $overlapPx = [int][Math]::Round($h * 0.08)
        $bandH = [int][Math]::Ceiling($h / [double]$Strips)
        for ($i = 0; $i -lt $Strips; $i++) {
            $y0 = [Math]::Max(0, $i * $bandH - $overlapPx)
            $y1 = [Math]::Min($h, ($i + 1) * $bandH + $overlapPx)
            $rect = New-Object System.Drawing.Rectangle(0, $y0, $w, ($y1 - $y0))
            $scale = if ($w -lt 1400) { 1.6 } else { 1.0 }
            $stripBmp = [ManuscriptLabV2]::CropAndScale($enhanced, $rect, $scale)
            $pctStart = [int][Math]::Round(($y0 * 100.0) / $h)
            $pctEnd = [int][Math]::Round(($y1 * 100.0) / $h)
            $stripName = ("strip_{0:D2}_y{1:D2}to{2:D2}pct.png" -f ($i + 1), $pctStart, $pctEnd)
            $stripPath = Join-Path $OutputDir $stripName
            $stripBmp.Save($stripPath, [System.Drawing.Imaging.ImageFormat]::Png)
            $stripBmp.Dispose()
            Write-Output "Saved: $stripPath"
        }
    }

    # Targeted Zoom Crop (backward-compatible)
    if ($CropPct -ne "") {
        $parts = $CropPct -split "," | ForEach-Object { [double]($_.Trim()) }
        if ($parts.Count -ne 4) { throw "CropPct must be 'X,Y,W,H' in percentages (0..100)." }
        $cx = [Math]::Max(0, [int][Math]::Round($w * ($parts[0] / 100.0)))
        $cy = [Math]::Max(0, [int][Math]::Round($h * ($parts[1] / 100.0)))
        $cw = [Math]::Min($w - $cx, [Math]::Max(10, [int][Math]::Round($w * ($parts[2] / 100.0))))
        $ch = [Math]::Min($h - $cy, [Math]::Max(10, [int][Math]::Round($h * ($parts[3] / 100.0))))
        $cRect = New-Object System.Drawing.Rectangle($cx, $cy, $cw, $ch)

        $cropColor = [ManuscriptLabV2]::CropAndScale($workBmp, $cRect, 2.5)
        $cropEnh = [ManuscriptLabV2]::CropAndScale($enhanced, $cRect, 2.5)
        $cropColor.Save((Join-Path $OutputDir "crop_zoom_color.png"), [System.Drawing.Imaging.ImageFormat]::Png)
        $cropEnh.Save((Join-Path $OutputDir "crop_zoom_enhanced.png"), [System.Drawing.Imaging.ImageFormat]::Png)
        $cropColor.Dispose()
        $cropEnh.Dispose()
        Write-Output "Saved: crop_zoom_color.png & crop_zoom_enhanced.png"
    }

    $enhanced.Dispose()
}
finally {
    if ($disposedWork -and $null -ne $workBmp) { $workBmp.Dispose() }
    $rawBmp.Dispose()
}
