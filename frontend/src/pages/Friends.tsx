import Friend from "../features/friends/components/Friend";
import IconSelect from "../components/ui/IconSelect";
import { MagnifyingGlassIcon, SortAscendingIcon, SortDescendingIcon } from "@phosphor-icons/react";
import type { FriendshipSort } from "../client";
import TopHeader from "../components/layout/TopHeader";
import FriendRequest from "../features/friends/components/FriendRequest"
import SentRequest from "../features/friends/components/SentRequest";
import { useState } from 'react';
import { useTranslation } from "react-i18next";

function Friends()
{
  const [id, setId] = useState(0);
  const [search, setSearch] = useState("");
  const [sort, setSort] = useState<FriendshipSort>("asc");
  const SECTIONS = [Friend, FriendRequest, SentRequest];
  const ActiveSection = SECTIONS[id];
  const { t } = useTranslation('friends')
  const menuItems = [t("friends"), t("requests"), t("sent")];

  function changeTab(index: number)
  {
    setId(index);
    window.scrollTo(0, 0);
  }

  function changeSearch(value: string)
  {
    setSearch(value);
    window.scrollTo(0, 0);
  }

  function changeSort(value: string)
  {
    setSort(value === "desc" ? "desc" : "asc");
    window.scrollTo(0, 0);
  }

  return (
    <>
      <section tabIndex={0} className="w-full sm:w-150 min-w-0 max-w-full border-x border-rule-light dark:border-rule-dim">
        <div className="sticky top-0 z-10 bg-light-bg dark:bg-dark-bg">
          <TopHeader title={t("friends")} menuItems={menuItems} onSetId={changeTab} id={id} />
          <div role="search" className="flex gap-2 px-4 py-3 border-b border-rule-light dark:border-rule-dim">
            <label className="flex items-center gap-2 min-w-0 flex-1 p-2 border border-inherit rounded-full focus-within:ring-2 focus-within:ring-primary">
              <MagnifyingGlassIcon size={20} weight="bold" className="shrink-0 text-ink-gray dark:text-ink-slate" />
              <input type="search" value={search} onChange={(e) => changeSearch(e.target.value)}
                aria-label={t("search")} placeholder={t("search")}
                className="w-full min-w-0 outline-none placeholder-ink-gray dark:placeholder-ink-slate" />
            </label>
            <IconSelect
              icon={sort === "asc" ? SortAscendingIcon : SortDescendingIcon}
              label={t("sort")}
              value={sort}
              onChange={changeSort}
              options={[
                { value: "asc", label: t("oldest") },
                { value: "desc", label: t("newest") },
              ]}
            />
          </div>
        </div>
        <ActiveSection search={search} sort={sort} />
      </section>
    </>
  );
}

export default Friends;
