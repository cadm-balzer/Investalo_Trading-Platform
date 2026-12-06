import { notFound } from "next/navigation";
import { Brand } from "@/components/icons";
import { InvitationForm } from "@/components/invitation-form";
import { userManagementEnabled } from "@/lib/user-management-server";

export const dynamic = "force-dynamic";
export const metadata = { title: "Einladung", referrer: "no-referrer" };

export default function Page() {
  if (!userManagementEnabled()) notFound();
  return <main className="login-page">
    <header className="login-header"><Brand /></header>
    <section className="login-panel invitation-panel"><h1>Einladung zum Cockpit</h1><InvitationForm /></section>
  </main>;
}
