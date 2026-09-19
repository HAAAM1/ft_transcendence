# Coursebase prototype

An interactive React prototype for a community learning platform. Members can discover and enroll in courses, publish rich-text lessons with images, preview and edit their courses, view analytics, join enrollment-gated course chats, manage friends, and view public profiles.

The editable application source lives in `prototype/`. The production build is deployed at the repository root for GitHub Pages.

## Local development

```sh
cd prototype
npm install
npm run dev
```

Run verification and create the Pages build:

```sh
cd prototype
npm test
npm run build
```

The build uses relative asset paths so it works at `https://mohamednasih.github.io/ft_transcendence/`.
