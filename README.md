README

College Degree Planner:
  A streamlit application that calculates academic degree progress, manages course requirements, and visualizes academic milestones.

Features:
  Progress Tracking: Visually monitor completed courses and remaining degree requirements
  
  Course Storage: Stores, retrieves, and updates course data locally
  
  User Interface: Interactive frontend that updates degree progress as academic records are modified
  
  Session Management: Maintains user data across multiple sessions and interactions

Tech Stack:
  Language: Python
  Frontend Framework: Streamlit
  Database: SQLite

Architecture:
  Database [SQLite]: Designed a relational database schema to persistently track course statuses, credit hours, and degree prerequisites.

  Backend Logic [Python]: Serves as the bridge, executing queries and handling the data mapping configurations required to translate raw database rows into readable course objects.

  Interactive Frontend [Streamlit]: Leverages session state management to create a stateless UI that accurately depicts 
  a semester-by-semester schedule and updates in real-time as users modify their academic plan.

What I Learned:
  I gained hands-on experience translating raw relational data from an SQLite database into structured Python objects that the frontend could actually read and manipulate.
  
  I learned how to logically organize a codebase directory; separating the database initialization, backend logic, and frontend components made the project much easier to scale and identify errors.
