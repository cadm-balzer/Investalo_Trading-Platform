"use client";

import Link from "next/link";
import { useId, useState } from "react";
import { Icon } from "./icons";

import { accountNavigation } from "../lib/account-navigation";

export function AccountNavigation({ section }: { section: string }) {
  const submenu = useId();
  const activeChild = accountNavigation.some(item => item.section === section);
  const [expanded, setExpanded] = useState(activeChild);
  return <div className="account-nav">
    <div className="account-nav-row">
      <Link className={`nav-link${section === "account" ? " active" : ""}`} href="/account/settings"
        aria-current={section === "account" ? "page" : undefined}>
        <Icon name="shield" /><span>Account Settings</span>
      </Link>
      <button type="button" className="account-nav-toggle" aria-expanded={expanded} aria-controls={submenu}
        aria-label={expanded ? "Account Settings einklappen" : "Account Settings aufklappen"}
        onClick={() => setExpanded(current => !current)}><span aria-hidden="true" /></button>
    </div>
    <div id={submenu} className="account-nav-children" hidden={!expanded}>
      {accountNavigation.map(item => <Link key={item.section} href={item.href}
        className={`nav-link${section === item.section ? " active" : ""}`}
        aria-current={section === item.section ? "page" : undefined}>{item.label}</Link>)}
    </div>
  </div>;
}
