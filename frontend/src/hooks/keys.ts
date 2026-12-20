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
  liked: (accountId: number, limit: number) =>
    [...posts, "liked", accountId, limit] as const,
  bookmarks: (accountId?: number) => [...posts, "bookmarks", accountId] as const,
  trending: [...posts, "trending"] as const,
  friends: [...posts, "friends"] as const,
};
