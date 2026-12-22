import { useSearchFriendRequests } from "../../../hooks/friends";
import type { FriendSearchProps } from "../types";
import RequestList from "./RequestList";

export default function FriendRequest({ search, sort }: FriendSearchProps)
{
  const requests = useSearchFriendRequests(search, "pending", sort, "received");
  return <RequestList query={requests} direction="received" search={search} />;
}
