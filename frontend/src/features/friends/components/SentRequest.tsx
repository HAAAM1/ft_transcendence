import { useSearchFriendRequests } from "../../../hooks/friends";
import type { FriendSearchProps } from "../types";
import RequestList from "./RequestList";

export default function SentRequest({ search, sort }: FriendSearchProps)
{
  const requests = useSearchFriendRequests(search, "pending", sort, "sent");
  return <RequestList query={requests} direction="sent" search={search} />;
}
