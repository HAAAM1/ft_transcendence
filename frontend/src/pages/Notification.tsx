import TopHeader from "../components/layout/TopHeader";
import NotificationItem from "../features/notifications/components/NotificationItem";
import SearchBar from "../components/ui/SearchBar";
import { useTranslation } from "react-i18next";
import { useMarkRead, useNotifications } from "../hooks/notifications";

function Notification()
{
  const { t } = useTranslation("notifications");
  const list = useNotifications();
  const read = useMarkRead();

  return (
    <>
      <section tabIndex={0} className="w-full sm:w-150 max-w-full border-x border-rule-light dark:border-rule-dim">
        <TopHeader title={t("title")} />
        {list.isPending && <p role="status" className="p-4 text-center">{t("loading")}</p>}
        {list.data?.length === 0 && <p className="p-4 text-center">{t("empty")}</p>}
        <ul className="border-inherit">
          {list.data?.map(item => (
            <NotificationItem key={item.id} item={item} onRead={() => read.mutate(item.id)} />
          ))}
        </ul>
        {list.isError && <p role="alert" className="text-center p-4">{t("error")}</p>}
        {(list.isError || list.hasNextPage) && (
          <button
            className="btn-outline block mx-auto my-4"
            disabled={list.isFetching}
            onClick={() => list.isError && !list.isFetchNextPageError ? list.refetch() : list.fetchNextPage()}
          >
            {list.isError ? t("retry") : t("more")}
          </button>
        )}
      </section>
      <SearchBar />
    </>
  );
}

export default Notification;
