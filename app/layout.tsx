import "./globals.css";
import Link from "next/link";
import { me, labStatus } from "@/lib/supabase";

export const metadata = { title: "human.", description: "Análises ao sangue em casa. Informação de saúde, não diagnóstico." };

export default async function Root({ children }: { children: React.ReactNode }) {
  const { user } = await me();
  const lab = await labStatus();
  return (
    <html lang="pt-PT"><head>
      <link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;700;800&display=swap" />
    </head><body>
      {lab.closed && <div className="banner">{lab.message}{lab.resume_date ? ` Retomamos a ${lab.resume_date}.` : ""}</div>}
      <header className="top"><div className="wrap">
        <Link href="/" className="logo">human.</Link>
        <nav><Link href="/ativar">Ativar kit</Link>{user ? <Link href="/conta">A minha conta</Link> : <Link href="/entrar">Entrar</Link>}</nav>
      </div></header>
      <div className="wrap"><main>{children}</main>
      <footer>
        <p>As análises são feitas por laboratório parceiro. O conteúdo da human. é informativo, não é diagnóstico e não substitui o teu médico.</p>
        <p><Link href="/legal">Legal e privacidade</Link></p>
      </footer></div>
    </body></html>
  );
}
