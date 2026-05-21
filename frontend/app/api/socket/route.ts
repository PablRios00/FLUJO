export async function GET() {
  return Response.json({ socket: process.env.NEXT_PUBLIC_WS_URL || "http://localhost:8000" });
}
