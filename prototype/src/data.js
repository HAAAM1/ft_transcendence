const lesson = (title, kicker, paragraphs, takeaway, image = null) => ({ title, kicker, paragraphs, takeaway, image });

export const seedCourses = [
  { id:'data', creatorId:'sara', title:'Introduction to data analysis', subject:'Data science', level:'Beginner', teacher:'Sara Bennani', initials:'SB', duration:'45 min', image:'course-data.svg', color:'#dce8db', description:'Turn everyday numbers into meaningful stories. Learn to read, question, and explain data with confidence.', outcomes:['Read a dataset and ask useful questions','Compare the mean and median','Recognize outliers and communicate insights'], lessons:[
    lesson('Getting to know your data','Start with the right question',['A dataset is a collection of observations. Rows usually represent individual observations, while columns describe their properties. In a class survey, each row could be a student and each column their study time or favorite subject.','Before calculating anything, ask what each row represents, how the observations were collected, and whether any values are missing. These questions help you avoid conclusions that the data cannot support.'],'Start with a question, then check whether your data can answer it.','course-data.svg'),
    lesson('Reading a distribution','Look at the shape first',['A distribution describes how values are spread. Imagine the daily reading times of five students: 10, 15, 15, 20, and 60 minutes. Most students read for 10–20 minutes, with one much longer session.','The range is the largest value minus the smallest: 60 − 10 = 50 minutes. The range tells us about spread, but says little about where most values sit.'],'Describe both the typical values and the spread.'),
    lesson('Mean and median','Two views of the center',['The mean adds all values and divides by their count. For 2, 3, 3, 4, and 28, the sum is 40 and the mean is 8.','The median is the middle value after sorting. Here the third value is 3. With an even number of values, average the two middle values. The mean and median answer slightly different questions.'],'Mean = sum ÷ count. Median = middle of the sorted values.'),
    lesson('Understanding outliers','When the average doesn’t tell the story',['The mean uses every value in a dataset. A single unusually large value can pull it away from what most observations look like.','For 2, 3, 3, 4, and 28, most values are between 2 and 4. The outlier, 28, pulls the mean up to 8. The median stays at 3, so it describes the center of these typical values more closely.','An outlier is not automatically an error. Investigate its source before deciding whether to exclude it. It might be a valid and important observation.'],'Use the median when extreme values would make the mean misleading.','course-data.svg'),
    lesson('Choosing a useful chart','Make the comparison easy to see',['Bar charts compare categories. Line charts show change across an ordered sequence such as time. A scatter plot compares two numerical variables.','Label axes, include units, and choose scales carefully. Remove decoration that distracts from the comparison.'],'Choose the chart that makes your question easiest to answer.'),
    lesson('Telling the story','Add context to the finding',['Start with your question, describe the evidence, and explain what it suggests. Keep observations separate from explanations: two variables moving together does not prove one causes the other.','Summarize 2, 3, 3, 4, and 28 in two sentences. Mention the typical value and the unusual observation. Then describe one question you would ask before making a decision.'],'Communicate what you know, what you do not know, and what to investigate next.') ] },
  { id:'python', creatorId:'youssef', title:'Python for curious minds', subject:'Development', level:'Beginner', teacher:'Youssef Amrani', initials:'YA', duration:'30 min', image:'course-python.svg', color:'#dfe7ef', description:'A friendly first step into programming. Turn small ideas into clear, readable Python.', outcomes:['Understand variables and types','Work with lists and loops','Write a reusable function'], lessons:[
    lesson('A place for your ideas','One small step at a time',['Python reads instructions in order. The expression print("Hello, world!") displays a greeting. Text between quotes is called a string.','Begin with a small task, describe the steps in plain language, then translate each step into code.'],'Break a problem into small, understandable steps.','course-python.svg'),
    lesson('Names and values','Variables help you remember',['The statement minutes = 20 binds the name minutes to the number 20. You can use that name in expressions: minutes + 10 evaluates to 30.','Choose names that explain the meaning of a value, such as reading_minutes.'],'A descriptive name is a small piece of documentation.'),
    lesson('Lists and loops','Work with a collection',['A list groups values: scores = [2, 3, 3, 4, 28]. Indexing starts at zero, so scores[0] is 2.','A for loop visits each item. You can use sum(scores) and len(scores) to calculate their mean.'],'Use collections to organize values and loops to process them.'),
    lesson('Your first function','Give an idea a name',['A function groups instructions behind a name. It can accept inputs and return an output.','Keep each function focused on one job. Check ordinary inputs and edge cases before using it in a larger program.'],'Small, focused functions are easier to understand and check.') ] },
  { id:'design', creatorId:'lina', title:'The language of visual design', subject:'Design', level:'Beginner', teacher:'Lina Idrissi', initials:'LI', duration:'25 min', image:'course-design.svg', color:'#eee4d2', description:'Learn to see like a designer through thoughtful typography, color, and composition.', outcomes:['Create a clear visual hierarchy','Use spacing intentionally','Choose accessible colors'], lessons:[
    lesson('Seeing the hierarchy','Show where to begin',['Visual hierarchy gives elements an order of importance. Size, weight, position, and contrast guide attention toward a title before supporting details.','Try squinting at a page. The elements that remain visible usually dominate. Ask whether readers need those elements first.'],'Make important information easiest to find.','course-design.svg'),
    lesson('Space is part of the design','Give ideas room to breathe',['Spacing creates relationships. Items close together feel like a group; larger gaps separate different ideas.','Choose a small set of spacing values and reuse them. A predictable rhythm lets readers focus on content.'],'Use proximity to show which elements belong together.'),
    lesson('Color with purpose','Support the meaning',['Use color to create emphasis and reinforce structure. A restrained palette often communicates more clearly than competing accents.','Never communicate essential meaning through color alone. Pair status colors with text or an icon.'],'Combine color with labels so everyone understands the message.') ] }
];

const topics = [
  ['JavaScript essentials','Development','course-python.svg'],['Web accessibility','Development','course-design.svg'],['Product design','Design','course-design.svg'],
  ['Statistics in practice','Data science','course-data.svg'],['Creative writing','Humanities','course-design.svg'],['Digital marketing','Business','course-data.svg'],
  ['Project management','Business','course-data.svg'],['Machine learning','Data science','course-data.svg'],['UI engineering','Development','course-python.svg'],
  ['Research methods','Humanities','course-data.svg'],['Financial literacy','Business','course-data.svg'],['Photography basics','Creative','course-design.svg'],
  ['Public speaking','Communication','course-design.svg'],['Cybersecurity foundations','Development','course-python.svg'],['Entrepreneurship','Business','course-data.svg'],
  ['Information architecture','Design','course-design.svg'],['SQL and databases','Data science','course-python.svg'],['Team leadership','Communication','course-data.svg'],
  ['French conversation','Languages','course-design.svg'],['Sustainable technology','Science','course-data.svg']
];
const creators = [
  ['salma','Salma El Fassi','SE'],['omar','Omar Rahal','OR'],['nora','Nora Benali','NB'],['ilyas','Ilyas Karim','IK'],
  ['meryem','Meryem Alaoui','MA'],['adam','Adam Haddad','AH'],['sara','Sara Bennani','SB'],['youssef','Youssef Amrani','YA'],['lina','Lina Idrissi','LI'],['me','Amine Lahlou','AL']
];
const stages = ['Foundations','Practical guide','Projects','Deep dive','Everyday skills'];
const lessonSteps = ['Understand the foundations','Study a real example','Practice the core method','Avoid common mistakes','Build a complete project'];

function expandedLesson(topic, step, index) {
  const paragraphs = [
    `${topic} becomes much easier when you connect the vocabulary to a concrete purpose. In this lesson, we begin with ${step.toLowerCase()} and examine why it matters in real work. You will pause at each decision, identify the information available, and explain the reasoning in your own words. The aim is not to memorize isolated rules, but to build a mental model that you can reuse when the context changes.`,
    `Consider a small team preparing a new project. They need to use ${topic.toLowerCase()} to move from an unclear goal to an observable result. We will separate assumptions from evidence, compare two possible approaches, and note the trade-offs of each choice. As you read, keep a short list of questions and test every recommendation against the example rather than accepting it without context.`,
    `A useful practice routine has three parts: describe the situation precisely, choose one method, and review the result with a clear criterion. Repeat the routine with a slightly different example so that the method does not depend on one perfect case. If the outcome is surprising, trace the steps, locate the first unsupported assumption, and revise only that part before trying again.`,
    `By the end of this lesson, you should be able to teach the central idea to another learner, demonstrate it with an original example, and name one limitation. Write a short explanation without looking back at the text, then compare it with the lesson takeaway. That final reflection turns passive reading into knowledge you can apply in the next lesson and in your own projects.`
  ];
  return lesson(`${String(index+1).padStart(2,'0')} · ${step}`,`A detailed, practical chapter about ${topic.toLowerCase()}`,paragraphs,`Use ${step.toLowerCase()} as a repeatable process: observe, choose, test, and reflect.`);
}

const generatedCourses = Array.from({length:97},(_,index)=>{
  const [topic,subject,image] = topics[index%topics.length];
  const stage = stages[Math.floor(index/topics.length)%stages.length];
  const [creatorId,teacher,initials] = creators[index%creators.length];
  const title = `${topic}: ${stage}`;
  return {
    id:`course-${String(index+4).padStart(3,'0')}`, creatorId, title, subject,
    level:index%3===0?'Beginner':index%3===1?'Intermediate':'All levels', teacher, initials,
    duration:`${30+(index%4)*10} min`, image, color:['#dce8db','#dfe7ef','#eee4d2'][index%3],
    description:`A thoughtful, hands-on course that makes ${topic.toLowerCase()} understandable through guided explanations, realistic examples, reflection, and a complete final project.`,
    outcomes:[`Explain the essential ideas behind ${topic.toLowerCase()}`,`Apply a reliable process to realistic situations`,`Create and review an independent project`],
    lessons:lessonSteps.map((step,lessonIndex)=>expandedLesson(topic,step,lessonIndex))
  };
});

const expandedSeedCourses = seedCourses.map(course=>({
  ...course,
  lessons:course.lessons.map((item,index)=>({
    ...item,
    paragraphs:[...item.paragraphs,...expandedLesson(course.title,item.title,index).paragraphs].slice(0,4)
  }))
}));

export const allCourses = [...expandedSeedCourses,...generatedCourses];

export const seedStudents = [
  { id:'salma', name:'Salma E.', initials:'SE', focus:'Data science', courses:['data'], online:true },
  { id:'omar', name:'Omar R.', initials:'OR', focus:'Development', courses:['data','python'], online:true },
  { id:'nora', name:'Nora B.', initials:'NB', focus:'Visual design', courses:['design'], online:false },
  { id:'ilyas', name:'Ilyas K.', initials:'IK', focus:'Python learner', courses:['python'], online:true },
  { id:'meryem', name:'Meryem A.', initials:'MA', focus:'Data & design', courses:['data','design'], online:false },
  { id:'adam', name:'Adam Haddad', initials:'AH', focus:'Development', bio:'I turn small ideas into useful web projects.', location:'Casablanca, Morocco', courses:['python'], online:false },
  { id:'sara', name:'Sara Bennani', initials:'SB', focus:'Data science', bio:'Curious about evidence, clear explanations, and better decisions.', location:'Rabat, Morocco', courses:['data'], online:true },
  { id:'youssef', name:'Youssef Amrani', initials:'YA', focus:'Software development', bio:'Learning in public and building friendly introductions to code.', location:'Tangier, Morocco', courses:['python'], online:false },
  { id:'lina', name:'Lina Idrissi', initials:'LI', focus:'Visual design', bio:'Designer interested in type, systems, and accessible interfaces.', location:'Marrakesh, Morocco', courses:['design'], online:true }
];

export const createSeedState = () => ({
  courses:structuredClone(allCourses),
  enrolled:['data',...allCourses.filter(course=>course.creatorId==='me').map(course=>course.id)],
  saved:['design'],
  completed:{data:[0,1]},
  last:{data:2},
  students:structuredClone(seedStudents),
  friends:['salma','omar'],
  profile:{id:'me',name:'Amine Lahlou',initials:'AL',focus:'Data science learner',bio:'I enjoy learning through practical examples and sharing useful notes with others.',location:'Casablanca, Morocco',website:'',online:true},
  messages:[
    {id:'welcome',course:'data',author:'Sara Bennani',role:'Teacher',text:'Welcome to the live course chat! What is one question you would like to answer with data?',time:'Course welcome'},
    {id:'peer-data',course:'data',author:'Salma E.',role:'Student',text:'I am comparing mean and median—happy to study together.',time:'12 min ago'},
    {id:'welcome-python',course:'python',author:'Youssef Amrani',role:'Teacher',text:'Welcome! Share what you would love to build with Python.',time:'Course welcome'},
    {id:'welcome-design',course:'design',author:'Lina Idrissi',role:'Teacher',text:'Welcome to the studio. Post a design you noticed today and tell us why it works.',time:'Course welcome'}
  ]
});
