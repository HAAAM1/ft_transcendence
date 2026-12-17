import {
    type RouteConfig,
    index,
    layout,
    route,
} from "@react-router/dev/routes";

export default [
    layout("./layouts/AuthLayout.tsx", [
        index("./pages/Signup.tsx"),
        route("/login", "./pages/LogIn.tsx"),

    ]),
    layout("./layouts/LabLayout.tsx", [
        route("/lab", "./pages/Lab.tsx"),

    ]),
    layout("./layouts/AppLayout.tsx", [
        route("/home", "./pages/Home.tsx"),
        route("/explore", "./pages/Explore.tsx"),
        route("/notifications", "./pages/Notification.tsx"),
        route("/friends", "./pages/Friends.tsx"),
        route("/chat/", "./pages/Chat.tsx", [
            index("./features/chat/components/ChatSideBar.tsx"),
            route("conversation/:id", "./features/chat/components/Conversation.tsx")
        ]),
        route("/profile/:id?", "./pages/Profile.tsx"),
        route("/settings", "./pages/Settings.tsx", [
            index("./pages/SettingsMenu.tsx"),
            route("profile/:id", "./features/settings/components/UpdateProfile.tsx"),
            route("profile/avatar", "./features/settings/components/EditAvatar.tsx"),
            route("email", "./features/settings/components/UpdateEmail.tsx"),
            route("password", "./features/settings/components/UpdatePassword.tsx"),
            route("language", "./features/settings/components/LanguageSwitcher.tsx"),
            route("delete", "./features/settings/components/DeleteAccount.tsx")
        ]),
        route("/post/:id", "./features/posts/components/PostPage.tsx"),
    ]),
    route("*?", "catchall.tsx"),
] satisfies RouteConfig;
