/** The version that is live now; an open page compares it with its own (lib/pwa.ts watchVersion). */
export const GET = () => Response.json({ version: process.env.NEXT_PUBLIC_VERSION ?? "" });
