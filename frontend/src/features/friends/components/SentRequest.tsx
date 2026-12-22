import { useGetSentFriendRequests } from "../../../hooks/friends";
import RequestList from "./RequestList";

export default function SentRequest()
{
  const requests = useGetSentFriendRequests();
  return <RequestList query={requests} direction="sent" />;
}
