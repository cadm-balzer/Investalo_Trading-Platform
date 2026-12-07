import { notFound } from "next/navigation";
import { Brand } from "@/components/icons";
import { InvitationForm } from "@/components/invitation-form";
import { getConfig } from "@/lib/config";
import { userManagementEnabled } from "@/lib/user-management-server";

export const dynamic = "force-dynamic";
export const metadata = { title: "Einladung", referrer: "no-referrer" };

export default async function Page() {
  if (!userManagementEnabled()) notFound();
  const { issuer } = await getConfig();
  return <main className="login-page">
    <header className="login-header"><Brand /></header>
    <section className="login-panel invitation-panel"><h1>Einladung zum Cockpit</h1><InvitationForm issuer={issuer} /></section>
  </main>;
}
