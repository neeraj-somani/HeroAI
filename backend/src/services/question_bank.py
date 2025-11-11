"""Static question bank for interview questions."""
from typing import Dict, List, Optional
import random


# Question bank organized by technology and difficulty
QUESTION_BANK: Dict[str, Dict[str, List[str]]] = {
    "Python": {
        "easy": [
            "What is Python and what are its key features?",
            "Explain the difference between a list and a tuple in Python.",
            "What are Python decorators? Give a simple example.",
            "What is the difference between `==` and `is` in Python?",
            "How do you handle exceptions in Python?",
            "What is a Python generator? How is it different from a regular function?",
            "Explain the Global Interpreter Lock (GIL) in Python.",
            "What are list comprehensions? Provide an example.",
            "What is the difference between `__str__` and `__repr__`?",
            "How do you create a virtual environment in Python?",
        ],
        "medium": [
            "Explain Python's memory management and garbage collection.",
            "What are context managers in Python? How do you create one?",
            "Explain the difference between `*args` and `**kwargs`.",
            "What is the difference between `__init__` and `__new__`?",
            "How does Python's multiple inheritance work? Explain the MRO (Method Resolution Order).",
            "What are metaclasses in Python? When would you use them?",
            "Explain the difference between shallow copy and deep copy.",
            "What are Python's async/await features? How do they work?",
            "Explain Python's descriptor protocol.",
            "What is the difference between `@staticmethod` and `@classmethod`?",
        ],
        "hard": [
            "Design and implement a custom Python metaclass that adds logging to all methods.",
            "Explain how Python's import system works and how to create custom importers.",
            "How would you implement a thread-safe singleton pattern in Python?",
            "Explain Python's descriptor protocol in detail and implement a custom descriptor.",
            "How does Python's garbage collector work? Explain reference counting and cycle detection.",
            "Design a system to handle millions of concurrent requests using Python's asyncio.",
            "Explain how to optimize Python code for performance. Discuss profiling tools.",
            "Implement a custom memory-efficient data structure using Python's `__slots__`.",
            "How would you implement a distributed task queue in Python?",
            "Explain Python's C extension API and how to create a C extension module.",
        ],
    },
    "JavaScript": {
        "easy": [
            "What is JavaScript and what are its key features?",
            "Explain the difference between `var`, `let`, and `const`.",
            "What is the difference between `==` and `===` in JavaScript?",
            "Explain JavaScript closures with an example.",
            "What is the `this` keyword in JavaScript?",
            "What are JavaScript promises? How do they work?",
            "Explain the difference between `null` and `undefined`.",
            "What is event bubbling and event capturing?",
            "What are arrow functions? How do they differ from regular functions?",
            "Explain JavaScript's hoisting concept.",
        ],
        "medium": [
            "Explain JavaScript's event loop and how asynchronous code works.",
            "What is the difference between `call`, `apply`, and `bind`?",
            "Explain JavaScript's prototypal inheritance.",
            "What are JavaScript modules (ES6)? How do they work?",
            "Explain the difference between `async/await` and promises.",
            "What is the difference between `setTimeout` and `setInterval`?",
            "Explain JavaScript's `this` binding in different contexts.",
            "What are JavaScript generators? How do they work?",
            "Explain the difference between `Object.create()` and `new` keyword.",
            "What is the difference between `Map` and `Object` in JavaScript?",
        ],
        "hard": [
            "Implement a custom JavaScript promise library from scratch.",
            "Explain JavaScript's memory management and garbage collection.",
            "Design a system to handle millions of concurrent WebSocket connections.",
            "How would you implement a custom JavaScript framework similar to React?",
            "Explain JavaScript's V8 engine internals and optimization techniques.",
            "Implement a custom JavaScript module bundler.",
            "How would you optimize a JavaScript application for performance?",
            "Explain JavaScript's WeakMap and WeakSet and their use cases.",
            "Design a state management system similar to Redux from scratch.",
            "How would you implement a custom JavaScript virtual DOM?",
        ],
    },
    "React": {
        "easy": [
            "What is React and what are its key features?",
            "Explain the difference between functional and class components.",
            "What are React hooks? Name some commonly used hooks.",
            "What is JSX? How does it differ from HTML?",
            "Explain the difference between props and state.",
            "What is the virtual DOM? How does React use it?",
            "What are React keys? Why are they important?",
            "Explain the component lifecycle in React.",
            "What is the difference between controlled and uncontrolled components?",
            "How do you handle events in React?",
        ],
        "medium": [
            "Explain React's reconciliation algorithm and how it works.",
            "What is the difference between `useState` and `useReducer`?",
            "Explain React's Context API and when to use it.",
            "What are React's performance optimization techniques?",
            "Explain the difference between `useEffect` and `useLayoutEffect`.",
            "What is React's Suspense? How does it work?",
            "Explain code splitting in React and how to implement it.",
            "What are React portals? When would you use them?",
            "Explain React's error boundaries and how to implement them.",
            "What is the difference between `useMemo` and `useCallback`?",
        ],
        "hard": [
            "Design and implement a custom React state management library.",
            "Explain React's Fiber architecture and how it works.",
            "How would you optimize a large React application for performance?",
            "Implement a custom React hook library for complex state management.",
            "Explain React Server Components and how they differ from client components.",
            "Design a system to handle real-time updates in a React application.",
            "How would you implement a custom React renderer?",
            "Explain React's concurrent features and how they improve performance.",
            "Design a testing strategy for a complex React application.",
            "How would you implement a custom React router from scratch?",
        ],
    },
    "Node.js": {
        "easy": [
            "What is Node.js and what are its key features?",
            "Explain the difference between Node.js and traditional server-side languages.",
            "What is the Node.js event loop?",
            "What is npm? How do you use it?",
            "Explain the difference between `require` and `import` in Node.js.",
            "What are Node.js streams? Give an example.",
            "What is the difference between `process.nextTick` and `setImmediate`?",
            "How do you handle errors in Node.js?",
            "What is the `package.json` file? What are its key fields?",
            "Explain the difference between `exports` and `module.exports`.",
        ],
        "medium": [
            "Explain Node.js's event-driven architecture.",
            "What is the difference between `cluster` and `worker_threads` in Node.js?",
            "How does Node.js handle asynchronous I/O?",
            "Explain Node.js's module system and how modules are loaded.",
            "What are Node.js buffers? When would you use them?",
            "Explain the difference between `process.env` and environment variables.",
            "What is middleware in Express.js? How does it work?",
            "How would you handle file uploads in Node.js?",
            "Explain Node.js's error handling best practices.",
            "What is the difference between `setTimeout` and `setImmediate` in Node.js?",
        ],
        "hard": [
            "Design a scalable Node.js architecture for handling millions of requests.",
            "Explain Node.js's V8 engine and how to optimize performance.",
            "How would you implement a custom Node.js module system?",
            "Design a real-time application using Node.js and WebSockets.",
            "Explain Node.js's memory management and how to prevent memory leaks.",
            "How would you implement a custom Node.js HTTP server?",
            "Design a microservices architecture using Node.js.",
            "Explain Node.js's security best practices and common vulnerabilities.",
            "How would you implement a custom Node.js task queue?",
            "Design a system for handling large file processing in Node.js.",
        ],
    },
    "SQL": {
        "easy": [
            "What is SQL and what are its main components?",
            "Explain the difference between `WHERE` and `HAVING` clauses.",
            "What is the difference between `INNER JOIN` and `LEFT JOIN`?",
            "What are SQL indexes? Why are they important?",
            "Explain the difference between `DELETE` and `TRUNCATE`.",
            "What is a primary key? What is a foreign key?",
            "What is the difference between `UNION` and `UNION ALL`?",
            "Explain SQL normalization and its benefits.",
            "What is the difference between `CHAR` and `VARCHAR`?",
            "What are SQL transactions? How do they work?",
        ],
        "medium": [
            "Explain SQL query optimization techniques.",
            "What is the difference between a correlated and non-correlated subquery?",
            "Explain SQL window functions and provide examples.",
            "What is the difference between `EXISTS` and `IN`?",
            "Explain SQL's ACID properties.",
            "What are database views? When would you use them?",
            "Explain SQL's different isolation levels.",
            "What is the difference between a clustered and non-clustered index?",
            "Explain SQL stored procedures and their benefits.",
            "What is the difference between `GROUP BY` and `PARTITION BY`?",
        ],
        "hard": [
            "Design a database schema for a large-scale e-commerce system.",
            "Explain SQL query execution plans and how to optimize them.",
            "How would you implement database sharding?",
            "Design a system for handling database replication and failover.",
            "Explain SQL's locking mechanisms and deadlock prevention.",
            "How would you optimize a database for high read and write loads?",
            "Design a data warehouse schema using star or snowflake schema.",
            "Explain SQL's different join algorithms and when to use each.",
            "How would you implement database partitioning?",
            "Design a system for handling database migrations in production.",
        ],
    },
    "System Design": {
        "easy": [
            "What is system design? What are its key components?",
            "Explain the difference between horizontal and vertical scaling.",
            "What is a load balancer? How does it work?",
            "What is caching? What are its benefits?",
            "Explain the difference between SQL and NoSQL databases.",
            "What is a CDN? How does it work?",
            "What is a microservices architecture?",
            "Explain the difference between synchronous and asynchronous communication.",
            "What is a message queue? Give an example.",
            "What is the difference between REST and GraphQL?",
        ],
        "medium": [
            "Design a URL shortener service like bit.ly.",
            "Design a chat application like WhatsApp.",
            "Design a file storage system like Google Drive.",
            "Explain database replication and its types.",
            "Design a rate limiting system.",
            "Explain CAP theorem and its implications.",
            "Design a distributed cache system.",
            "Explain database sharding strategies.",
            "Design a notification system.",
            "Explain the difference between eventual consistency and strong consistency.",
        ],
        "hard": [
            "Design a distributed system for handling millions of concurrent users.",
            "Design a real-time analytics system for processing billions of events.",
            "Design a search engine like Google.",
            "Design a social media platform like Twitter.",
            "Design a video streaming platform like YouTube.",
            "Design a distributed database system.",
            "Design a system for handling financial transactions at scale.",
            "Design a recommendation system for an e-commerce platform.",
            "Design a system for handling real-time multiplayer gaming.",
            "Design a system for processing and analyzing large-scale data.",
        ],
    },
}


def get_question(
    technology: str,
    difficulty: str,
    position: str = "Software Engineer",
    exclude_questions: Optional[set] = None,
) -> str:
    """
    Get a random question from the question bank, excluding already used questions.
    
    Args:
        technology: Technology name (e.g., "Python", "JavaScript", "React")
        difficulty: Difficulty level ("easy", "medium", "hard")
        position: Job position (currently not used, reserved for future use)
        exclude_questions: Optional set of question texts (normalized) to exclude
        
    Returns:
        A random question text that hasn't been used yet
        
    Raises:
        ValueError: If technology or difficulty is not found, or if all questions have been used
    """
    technology = technology.title()  # Normalize case
    
    if technology not in QUESTION_BANK:
        raise ValueError(f"Technology '{technology}' not found in question bank")
    
    if difficulty not in QUESTION_BANK[technology]:
        raise ValueError(
            f"Difficulty '{difficulty}' not found for technology '{technology}'"
        )
    
    questions = QUESTION_BANK[technology][difficulty]
    
    if not questions:
        raise ValueError(
            f"No questions available for {technology} at {difficulty} level"
        )
    
    # Filter out already used questions if exclude_questions is provided
    if exclude_questions:
        available_questions = [
            q for q in questions 
            if q.lower().strip() not in exclude_questions
        ]
        
        if not available_questions:
            # All questions have been used, raise an error
            raise ValueError(
                f"All questions for {technology} at {difficulty} level have already been used in this session. "
                f"Please use dynamic question generation or start a new session."
            )
        
        questions = available_questions
    
    return random.choice(questions)


def get_available_technologies() -> List[str]:
    """
    Get list of available technologies in the question bank.
    
    Returns:
        List of technology names
    """
    return list(QUESTION_BANK.keys())


def get_available_difficulties() -> List[str]:
    """
    Get list of available difficulty levels.
    
    Returns:
        List of difficulty levels
    """
    return ["easy", "medium", "hard"]


def get_question_count(technology: str, difficulty: str) -> int:
    """
    Get the number of questions available for a technology and difficulty.
    
    Args:
        technology: Technology name
        difficulty: Difficulty level
        
    Returns:
        Number of questions available
    """
    technology = technology.title()
    
    if technology not in QUESTION_BANK:
        return 0
    
    if difficulty not in QUESTION_BANK[technology]:
        return 0
    
    return len(QUESTION_BANK[technology][difficulty])

