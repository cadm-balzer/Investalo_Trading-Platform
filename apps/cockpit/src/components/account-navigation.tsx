"use client";

import Link from "next/link";
import { useId, useState } from "react";
import { Icon } from "./icons";

import { accountNavigation } from "../lib/account-navigation";

type MenuLink = { label: string; href: string; section: string };

export function AccountNavigation({ section }: { section: string }) {
  return <SettingsNavigation section={section} menu={{ href: "/account/settings", section: "account", label: "Account Settings" }}
    items={accountNavigation} />;
}

export function SettingsNavigation({ section, menu, items }: { section: string; menu: MenuLink; items: readonly MenuLink[] }) {
  const submenu = useId();
  const activeChild = items.some(item => item.section === section);
  const [expanded, setExpanded] = useState(activeChild);
  return <div className="account-nav">
    <div className="account-nav-row">
      <Link className={`nav-link${section === menu.section ? " active" : ""}`} href={menu.href}
        aria-current={section === menu.section ? "page" : undefined}>
        <Icon name="shield" /><span>{menu.label}</span>
      </Link>
      {items.length > 0 && <button type="button" className="account-nav-toggle" aria-expanded={expanded} aria-controls={submenu}
        aria-label={`${menu.label} ${expanded ? "einklappen" : "aufklappen"}`}
        onClick={() => setExpanded(current => !current)}><span aria-hidden="true" /></button>}
    </div>
    <div id={submenu} className="account-nav-children" hidden={!expanded}>
      {items.map(item => <Link key={item.section} href={item.href}
        className={`nav-link${section === item.section ? " active" : ""}`}
        aria-current={section === item.section ? "page" : undefined}>{item.label}</Link>)}
    </div>
  </div>;
}
