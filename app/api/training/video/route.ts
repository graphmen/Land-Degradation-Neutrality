import fs from "fs";
import path from "path";
import { NextRequest, NextResponse } from "next/server";

export const runtime = "nodejs";

const CANDIDATE_VIDEOS = [
  "EMA_LDN_Training_Master_FINAL_v3_1080p.mp4",
  "EMA_LDN_Training_Master_FINAL_1080p.mp4",
  "EMA_LDN_Training_Master_v2_1080p.mp4",
  "EMA_LDN_Synced_Master_1080p.mp4",
];

function findVideoPath(): string | null {
  const exportsDir = path.join(process.cwd(), "exports");
  for (const name of CANDIDATE_VIDEOS) {
    const full = path.join(exportsDir, name);
    if (fs.existsSync(full)) return full;
  }
  return null;
}

export async function HEAD() {
  const videoPath = findVideoPath();
  if (!videoPath) {
    return new NextResponse(null, { status: 404 });
  }
  const stat = fs.statSync(videoPath);
  return new NextResponse(null, {
    status: 200,
    headers: {
      "Content-Type": "video/mp4",
      "Content-Length": String(stat.size),
      "Accept-Ranges": "bytes",
    },
  });
}

export async function GET(req: NextRequest) {
  const videoPath = findVideoPath();
  if (!videoPath) {
    return NextResponse.json(
      { error: "Training video MP4 is not hosted on this server." },
      { status: 404 }
    );
  }

  const stat = fs.statSync(videoPath);
  const fileSize = stat.size;
  const range = req.headers.get("range");
  const isDownload = req.nextUrl.searchParams.get("download") === "1";

  const baseHeaders: Record<string, string> = {
    "Content-Type": "video/mp4",
    "Accept-Ranges": "bytes",
    "Cache-Control": "public, max-age=3600",
  };

  if (isDownload) {
    baseHeaders["Content-Disposition"] =
      'attachment; filename="EMA_Zimbabwe_LDN_Training_Video_1080p.mp4"';
  }

  if (range) {
    const match = range.match(/bytes=(\d+)-(\d*)/);
    if (match) {
      const start = parseInt(match[1], 10);
      const end = match[2] ? Math.min(parseInt(match[2], 10), fileSize - 1) : Math.min(start + 4 * 1024 * 1024 - 1, fileSize - 1);
      if (start >= fileSize || end < start) {
        return new NextResponse(null, {
          status: 416,
          headers: { "Content-Range": `bytes */${fileSize}` },
        });
      }
      const chunkSize = end - start + 1;
      const stream = fs.createReadStream(videoPath, { start, end });
      const webStream = new ReadableStream({
        start(controller) {
          stream.on("data", (chunk) => controller.enqueue(chunk));
          stream.on("end", () => controller.close());
          stream.on("error", (err) => controller.error(err));
        },
        cancel() {
          stream.destroy();
        },
      });

      return new NextResponse(webStream, {
        status: 206,
        headers: {
          ...baseHeaders,
          "Content-Range": `bytes ${start}-${end}/${fileSize}`,
          "Content-Length": String(chunkSize),
        },
      });
    }
  }

  const stream = fs.createReadStream(videoPath);
  const webStream = new ReadableStream({
    start(controller) {
      stream.on("data", (chunk) => controller.enqueue(chunk));
      stream.on("end", () => controller.close());
      stream.on("error", (err) => controller.error(err));
    },
    cancel() {
      stream.destroy();
    },
  });

  return new NextResponse(webStream, {
    status: 200,
    headers: {
      ...baseHeaders,
      "Content-Length": String(fileSize),
    },
  });
}
