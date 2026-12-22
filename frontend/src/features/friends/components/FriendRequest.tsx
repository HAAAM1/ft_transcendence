import { useGetReceivedFriendRequests } from "../../../hooks/friends";
import RequestList from "./RequestList";

export default function FriendRequest()
{
  const requests = useGetReceivedFriendRequests();
  return <RequestList query={requests} direction="received" />;
}
