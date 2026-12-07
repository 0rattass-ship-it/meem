import { createFileRoute } from "@tanstack/react-router";

export const Route = createFileRoute("/api/public/product-image/$")({
  server: {
    handlers: {
      GET: async ({ params }) => {
        const raw = (params as Record<string, string>)["_splat"] ?? "";
        const path = decodeURIComponent(raw).replace(/^\/+/, "");

        if (!path || path.includes("..") || path.length > 300) {
          return new Response("Not found", { status: 404 });
        }

        const { supabase: supabaseAdmin } = await import("@/integrations/supabase/client");

        // Only serve images that are attached to a product in the menu.
        const { data: product } = await supabaseAdmin
          .from("products")
          .select("id")
          .in("image_url", [path, `/api/public/product-image/${path}`])
          .limit(1)
          .maybeSingle();
        if (!product) return new Response("Not found", { status: 404 });

        const { data, error } = await supabaseAdmin.storage.from("product-images").download(path);
        if (error || !data) {
          console.error("product-image download failed", path, error?.message);
          return new Response("Not found", { status: 404 });
        }

        return new Response(data, {
          headers: {
            "Content-Type": data.type || "image/jpeg",
            "Cache-Control": "public, max-age=31536000, immutable",
            "X-Content-Type-Options": "nosniff",
          },
        });
      },
    },
  },
});
