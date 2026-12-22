const user = ["user"] as const;
const posts = ["posts"] as const;

export const accountKeys = {
  all: user,
  current: user,
};

export const postKeys = {
  all: posts,
  detail: (postId: number) => [...posts, "detail", postId] as const,
  profile: (accountId: number) => [...posts, accountId] as const,
  search: (term: string) => [...posts, "search", term] as const,
  likedBy: (accountId: number) => [...posts, "liked", accountId] as const,
  liked: (accountId: number, limit: number) =>
    [...postKeys.likedBy(accountId), limit] as const,
  bookmarks: (accountId?: number) => [...posts, "bookmarks", accountId] as const,
  trending: [...posts, "trending"] as const,
  friends: [...posts, "friends"] as const,
};

const comments = ["comments"] as const;

export const commentKeys = {
  all: comments,
  profile: (accountId: number) => [...comments, "profile", accountId] as const,
  byPost: (postId: number) => [...comments, postId] as const,
  list: (postId: number) => [...comments, postId, "list"] as const,
  detail: (postId: number, commentId: number) =>
    [...comments, postId, "detail", commentId] as const,
};
