import { notFound } from "next/navigation";
import { AccountSetupGuide } from "@/components/account-setup-guide";
import { Brand } from "@/components/icons";
import { getConfig } from "@/lib/config";
import { userManagementEnabled } from "@/lib/user-management-server";

export const dynamic = "force-dynamic";
export const metadata = { title: "Konto einrichten", referrer: "no-referrer" };

export default async function Page() {
  if (!userManagementEnabled()) notFound();
  const { issuer } = await getConfig();
  return <main className="login-page">
    <header className="login-header"><Brand /></header>
    <section className="login-panel invitation-panel">
      <h1>Konto einrichten</h1>
      <AccountSetupGuide issuer={issuer} />
    </section>
  </main>;
}
