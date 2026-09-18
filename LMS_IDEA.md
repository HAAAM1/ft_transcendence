# Intelligent Course & Media Platform

A learning platform where teachers turn their course materials into guided learning experiences. Students follow lessons, discuss questions with their class, and ask an AI tutor that answers from the course’s own PDFs. Teachers see where learners struggle and improve the course accordingly.

## Who it serves

- **Students:** Find relevant courses, learn at their own pace, ask questions privately, and get help from classmates.
- **Teachers:** Build courses, publish materials, guide discussions, and understand what students need help with.
- **Admins:** Manage accounts, teacher permissions, course visibility, reports, and platform settings.

## 01 / Course discovery & enrollment

Help students choose a course that matches their interests, level, and available time.

- **Searchable catalog:** Search by title, topic, or teacher; filter by language, difficulty, subject, and estimated duration.
- **Course detail page:** Show learning outcomes, prerequisites, lesson outline, teacher profile, available languages, and a sample lesson before enrollment.
- **Enrollment options:** Teachers choose open enrollment or approval requests. Students can track pending requests and leave a course.
- **Personal learning space:** Separate enrolled courses, saved courses, and completed courses, with a “continue learning” shortcut.
- **Saved courses:** Bookmark interesting courses for later without enrolling immediately.
- **Course access:** Only enrolled students and assigned teachers can open private lessons, materials, and discussions.

## 02 / Course creation & learning

Give teachers control over the learning sequence and students a clear path through it.

- **Course builder:** Create a course with a description, outcomes, prerequisites, level, language, cover image, and topic tags.
- **Structured lessons:** Organize lessons into modules, reorder them, and combine written explanations, PDFs, images, and videos.
- **Draft & publish:** Prepare lessons privately, preview the student experience, and publish only when ready. Withdraw outdated material when needed.
- **Teaching team:** Invite another teacher to edit lessons or support students within a specific course.
- **Lesson progress:** Students mark lessons complete and see their overall progress. Completion reflects finished lessons, not an assessed qualification.
- **Resume learning:** Return to the last lesson and saved video position without searching through the course again.
- **Course announcements:** Teachers post updates about new lessons, changed materials, or important clarifications.

## 03 / Course materials & media

Keep the learning resources organized, readable, and tied to the right lesson.

- **Material library:** Upload PDFs, images, and videos; give each resource a clear title and description; attach it to one or more lessons.
- **In-page reading & playback:** Read PDFs and watch videos inside the course, with page navigation, playback speed, and captions when provided.
- **Upload feedback:** Show upload progress and understandable status messages when a file is ready, rejected, or still being prepared.
- **Replace a resource:** Publish an updated file while keeping its lesson placement. Make the current version clear to students.
- **Download permissions:** Teachers decide which materials enrolled students may download.
- **Tutor availability:** Clearly show which PDFs the AI tutor can use and which are still being prepared or cannot be read.

## 04 / AI tutor grounded in the course

A private study assistant that explains the teacher’s material and shows where its answers come from.

- **Ask about a PDF:** Ask “Why does this formula work?” or “Explain the example on page 12” while studying a lesson.
- **Checkable answers:** Answers cite the source document and page, with links back to the relevant passage.
- **Focused conversations:** Choose the current lesson, a specific PDF, or all available course PDFs as the question’s scope.
- **Different explanations:** Request a simpler explanation, a worked example, a comparison, or a summary of a selected section.
- **Practice from the material:** Generate practice questions, attempt an answer, and receive an explanation based on the course. These are study exercises, not graded assessments.
- **Honest limits:** If the materials do not contain enough information, the tutor says so and suggests asking the teacher instead of inventing an answer.
- **Private history:** Students revisit or delete their tutor conversations. Teachers see aggregate learning signals, not private conversation transcripts.
- **Useful feedback:** Mark an answer helpful or report an incorrect citation. Students can choose to share a particular answer with a teacher for review.
- **Current course knowledge:** Answers use the course’s published, available PDFs. Withdrawn materials stop being used as teaching references.

## 05 / Class discussions & moderation

Make each course a place where students can ask for help and teachers can keep the discussion useful.

- **Live course chat:** Enrolled students and assigned teachers exchange messages in a course room, with separate lesson discussions where useful.
- **Replies & context:** Reply to a particular message and link a lesson or resource so others understand the question.
- **Teacher guidance:** Pin useful explanations, highlight announcements, and mark a question answered after a helpful response.
- **Catch up easily:** Show unread messages and let students search earlier discussions before asking the same question again.
- **AI moderation:** Check messages for harassment, spam, and inappropriate content before they appear to the class.
- **Clear review status:** Tell the sender when a message is awaiting review. If the automated check is unavailable, keep the message pending for a human decision.
- **Human decisions:** Teachers review flagged messages in their own courses; admins handle escalations. Reviewers can approve, remove, or restore a message with a reason.
- **Community reporting:** Students report a message; repeat disruption can lead to a course chat restriction with a visible explanation.

## 06 / Personalized course recommendations

Help students decide what to study next, with suggestions they can understand and influence.

- **Interest profile:** Students choose topics, learning goals, preferred languages, and an approximate experience level.
- **Relevant suggestions:** Recommend courses using interests, saved courses, enrollments, and completed learning.
- **Explain the match:** Show reasons such as “Because you completed Introduction to Python” or “Matches your interest in data analysis.”
- **Respect prerequisites:** Distinguish suitable next courses from courses that require preparation; point students toward the foundation course first.
- **Student feedback:** “Not interested” and updated interests help improve future suggestions.
- **Good first visit:** New students receive suggestions from their stated interests and accessible introductory courses.
- **Personalization choice:** Students can turn personalization off and browse a general catalog instead.

## 07 / Teacher insights

Show teachers what is happening in their courses and where a change might help.

- **Course overview:** See enrollment totals, active learners, lesson completion, and course completion over a selected period.
- **Lesson drop-off:** Identify lessons where students stop progressing, with comparisons to earlier lessons.
- **Student progress:** View an enrolled student’s completed lessons and last course activity to support follow-up.
- **Common learning difficulties:** See aggregated topics students ask about, without exposing private tutor conversations or reports about very small groups.
- **Resource engagement:** Compare which PDFs and videos are opened and which lessons receive little attention. Clearly distinguish opening a resource from completing learning.
- **Tutor usefulness:** Track helpfulness feedback, unanswered questions, and reported citation problems to identify missing explanations in the course.
- **Discussion health:** See unanswered class questions, pending moderation reviews, and recurring reports.
- **Act on findings:** Open the affected lesson from a report, revise the explanation, and compare engagement across periods after the change.

## 08 / Administration, access & languages

Support an institution with clear responsibilities and a consistent experience across languages.

- **Account management:** Registration, sign-in, password recovery, profile editing, and account suspension with a stated reason.
- **Role management:** Admins assign teacher privileges. Teachers manage only their assigned courses; students access only the learning spaces they have joined.
- **Course oversight:** Admins review published courses, handle reports, and archive courses that should no longer accept students.
- **English, French & Arabic:** Students choose their interface language, including a right-to-left layout for Arabic.
- **Translated course information:** Teachers provide translated titles, descriptions, and lesson text. Clearly identify the available language of each resource.
- **Language-aware tutoring:** Students can request an explanation in their preferred language while keeping citations to the original course material.
- **Learning notifications:** Notify students about enrollment decisions, new lessons, teacher replies, and announcements, with notification preferences.
- **External integrations:** An authorized institutional application can browse permitted courses, manage allowed enrollments, or read approved progress summaries through the public API.
- **Integration controls:** Admins decide what each integration can access, review its activity, and revoke access when needed.

## A typical learning journey

- **Discover:** A student interested in data analysis finds an introductory course, checks its prerequisites, and enrolls.
- **Study:** They watch a lesson and open its PDF. A confusing example leads them to ask the tutor for a simpler explanation with a page reference.
- **Discuss:** They post a follow-up question in the lesson discussion. A teacher answers and pins the clarification for the class.
- **Improve:** The teacher notices that many learners struggle with the same topic and adds a clearer worked example to the lesson.
- **Continue:** After completing the course, the student receives a recommendation for a suitable next course, with the reason for the suggestion.
