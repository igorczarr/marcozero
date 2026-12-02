import { notFound } from "next/navigation";
import { LinkpageClassic } from "@/components/linkpage/LinkpageClassic";

async function getLinkpageData(slug: string) {
  const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000";
  try {
    const res = await fetch(`${API_URL}/api/client-portal/public/linkpage/${slug}`, {
      next: { revalidate: 60 } // Cache por 1 minuto
    });
    if (!res.ok) return null;
    return await res.json();
  } catch (err) {
    return null;
  }
}

export default async function PublicLinkpage({ params }: { params: Promise<{ slug: string }> }) {
  const { slug } = await params;
  const data = await getLinkpageData(slug);

  if (!data) {
    notFound();
  }

  // No MVP só temos o modelo 'classic'
  // const { model, data: pageData } = data.linkpage;
  const pageData = data.linkpage.data || data.linkpage;

  return (
    <div className="min-h-screen bg-[#05070D]">
      <LinkpageClassic data={pageData} />
    </div>
  );
}
