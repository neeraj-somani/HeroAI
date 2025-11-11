Key features of my project:

Project Title: Agentic AI interview Assistant
Project problem statement: 
Building a multi-agent system that enables users to record their responses on any topic in either text or audio format. The platform leverages specialized AI agents to analyze these responses and provide actionable feedback for improvement. Each AI agent acts as an evaluator, delivering assessment across key metrics such as confidence, completeness, technical depth, and communication skills.

A dedicated RAG (Retrieval-Augmented Generation) agent is further tailored to each user, drawing on data from their previous interviews to deliver personalized guidance and track progress over time. This approach ensures feedback is not only comprehensive but also relevant to the user’s unique learning journey.


Tech stack: python, fastAPI, nextjs, reactjs, supabase, LangChain, Langsmith, LangGraph, vercel

Key features and functionality:
- create seperate phases for this project in an systematic order
- Deploying the application on vercel
- Signin/signup functionality that stores user level details in a seperate database in Supabase
- A setting icon, once user login to allow use to provide all needed API keys
- left panel allow user to choose from dropdown, position (role), technology, difficulty level
- Allow user to answer questions in text or audio format
- all audio input files must be saved in a seperate folder, create seperate folder for each user and all audio files related to respective user stores in this folder with correct timestamp. if possible, Please suggest a better way to store these audio input files. Utilize OpenAI Whisper for voice transcription. Please suggest if any other model or API can work better for this usecase
- all text input files must be saved in a seperate folder, create seperate folder for each user and all text input files related to respective user stores in this folder with correct timestamp. if possible, Please suggest a better way to store these text input files.
- provide Detailed Feedback on each answer, a Comprehensive evaluation of user answers
- All audio input must be display in text format on screen as well, when feedback generated.
- Context-aware follow-up question generation, utilizing user iputs from dropdown, position (role), technology, difficulty level and previous answers. A dedicated RAG (Retrieval-Augmented Generation) agent is further tailored to each user, drawing on data from their previous interviews to deliver personalized guidance and track progress over time. This approach ensures feedback is not only comprehensive but also relevant to the user’s unique learning journey.
- utilize uv package manager to handle libraries installation and management
- Tavily Agentic tool should be implemented to search for interview questions
- chunking size, using hybrid chunking, min:400 chars, max: 1000 chars
- make it easy to add other data sources in future, make system and architecture flexible and scalable
- make it easy to add other features in future, make system and architecture flexible and scalable.
- Create a seperate database and tables for Dashboard metrics
- A seperate dedicated page as Dashboard to showcase key metrics, like how many interviews done so far in total, how many interviews done respective to specific technology, performace related metrics on answers like confidence, completeness, technical depth, and communication skills. Suggest as per your understand and knowledge, what other metrics can be build and displayed here. multiple graphs o
- two seperate button on UI to go back to previous question and next button to go to next question.
- Qdrant in memory is our vector store
- multiple AI Agent can be build 
- make sure not to Over-Engineer anything in the project, want to keep it simple but great user friendly and useful for user.
- make sure we keep all history of user previous inteview sessions and question-answer. This will help us in analyzing continous progress of user.
- Intelligent Scoring: Get detailed feedback and scores for each answer
- Complete Evaluation: Receive an overall interview score and comprehensive report


How It Works:

Architecture
- The system consists of several LangGraph workflows:

Preparation Workflow:

- Company research agent
- Question preparation agent
- Supervisor for coordination

Evaluation Workflow:

- Answer evaluation agent
- Provides detailed feedback

Follow-up Workflow:

- Generates context-aware follow-up questions


Interview process Flow
- Setup: Enter company name, position, and difficulty level
- Question Generation: AI researches the company and creates a tailored question
- Your Answer: Provide your answer via text or voice
- Evaluation: Receive detailed feedback on your answer
- Follow-up question when user click on next button: Answer a follow-up question to deepen the practice



