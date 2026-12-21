import type { InfiniteData } from "@tanstack/react-query";
import type { PaginatedPosts, PostSearchResult } from "../client";
import useCustomToast from "./useCustomToast";
import { useTranslation } from "react-i18next";
import { NoCurrentAccountError } from "./accounts";
import { useNavigate } from "react-router";

export function selectPosts<T extends PaginatedPosts | PostSearchResult>({ pages }: InfiniteData<T>)
{
  return pages.flatMap((page) => page.posts);
}

export function getNextPostCursor(page: PaginatedPosts)
{
  return page.cursor;
}

export function usePostFeedback()
{
  const { showErrorToast, showSuccessToast } = useCustomToast();
  const { t } = useTranslation();
  const navigate = useNavigate();

  function onError(error: Error)
  {
    if (error instanceof NoCurrentAccountError)
    {
      navigate("/login");
      return;
    }
    showErrorToast(t(error?.message ?? ""));
  }

  return { onError, showSuccessToast };
}
