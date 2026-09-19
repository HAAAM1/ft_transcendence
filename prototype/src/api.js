import { allCourses, createSeedState, seedStudents } from './data.js';
export const STORAGE_KEY = 'coursebase-prototype-v1';

export function createApi(storage, delay = 160) {
  let state;
  try {
    const saved = JSON.parse(storage.getItem(STORAGE_KEY));
    state = saved?.courses?.length && Array.isArray(saved.enrolled) && saved.completed && saved.last && Array.isArray(saved.saved) && Array.isArray(saved.messages) ? saved : createSeedState();
  } catch { state = createSeedState(); }
  state.students = Array.isArray(state.students) ? state.students : structuredClone(seedStudents);
  state.friends = Array.isArray(state.friends) ? state.friends : ['salma','omar'];
  state.profile = state.profile || createSeedState().profile;
  const knownCourseIds = new Set(state.courses.map(course => course.id));
  state.courses.push(...structuredClone(allCourses.filter(course => !knownCourseIds.has(course.id))));
  state.courses.forEach(course => {
    const reference = allCourses.find(item => item.id === course.id);
    course.creatorId ||= reference?.creatorId || 'me';
    course.lessons?.forEach((item,index) => {
      if (item.paragraphs?.length < 4 && reference?.lessons[index]) item.paragraphs = [...item.paragraphs,...reference.lessons[index].paragraphs].slice(0,4);
    });
  });
  state.courses.filter(course => course.creatorId === 'me').forEach(course => { if (!state.enrolled.includes(course.id)) state.enrolled.push(course.id); });
  let queue = Promise.resolve();
  return {
    read: async () => { await queue; return structuredClone(state); },
    update: change => {
      const operation = queue.then(async () => {
        await new Promise(resolve => setTimeout(resolve, delay));
        const next = structuredClone(state); change(next);
        storage.setItem(STORAGE_KEY, JSON.stringify(next)); state = next;
        return structuredClone(state);
      });
      queue = operation.catch(() => {}); return operation;
    },
    tutor: async (courseId, index, question) => {
      await new Promise(resolve => setTimeout(resolve, 550));
      const item = state.courses.find(course => course.id === courseId)?.lessons[index];
      if (!item) throw Error('Lesson not found');
      const words = question.toLowerCase().match(/[a-z]{4,}/g) || [];
      const relevant = words.some(word => (item.title+' '+item.paragraphs.join(' ')).toLowerCase().includes(word)) || /summar|explain|simpl|example|quiz|mean|median|outlier/i.test(question);
      return relevant ? { text:`Here’s the key idea: ${item.takeaway}\n\n${item.paragraphs[0]}`, cited:true } : { text:'I can’t find enough in this lesson to answer that confidently. Try asking about its main idea, or post your question in the class discussion.', cited:false };
    }
  };
}
