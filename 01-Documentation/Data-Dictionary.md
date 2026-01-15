# MERN Database Schema Documentation

## Database: Project Direction (MongoDB)

### Collections Overview

This document provides a comprehensive overview of all MongoDB collections in the Project Direction application, their schemas, relationships, and relevance for BI analysis.

---

## 1. User Collection

**Purpose**: Stores user authentication and basic profile information.

**Schema**:
```javascript
{
  _id: ObjectId,
  email: String (unique, indexed),
  passwordHash: String,
  name: String,
  refreshToken: String,
  profile: ObjectId (ref: "Profile"),
  settings: {
    gamificationEnabled: Boolean (default: true),
    challengeFrequency: String (enum: "daily", "weekly", "off")
  },
  createdAt: Date,
  updatedAt: Date
}
```

**Key Fields**:
- `email`: Unique user identifier
- `name`: Display name
- `settings.gamificationEnabled`: Controls gamification features
- `createdAt`: User registration date

**Relationships**:
- One-to-One with Profile
- One-to-Many with Tasks, Tracks, Categories, Challenges, Reflections
- One-to-One with Gamification

---

## 2. Profile Collection

**Purpose**: Extended user preferences and settings.

**Schema**:
```javascript
{
  _id: ObjectId,
  userId: ObjectId (ref: "User", unique),
  bio: String,
  avatar: String,
  timezone: String (default: "UTC"),
  dateFormat: String (enum: "MM/DD/YYYY", "DD/MM/YYYY", "YYYY-MM-DD"),
  weekStartsOn: String (enum: "sunday", "monday"),
  notifications: {
    email: Boolean,
    push: Boolean,
    dailyReminder: Boolean,
    weeklyDigest: Boolean
  },
  productivity: {
    dailyGoal: Number (default: 5, min: 1, max: 20),
    focusSessionMinutes: Number (default: 25),
    breakMinutes: Number (default: 5)
  },
  createdAt: Date,
  updatedAt: Date
}
```

**Key Fields**:
- `productivity.dailyGoal`: Target tasks per day
- `productivity.focusSessionMinutes`: Pomodoro session length
- `timezone`: For time-based analysis

---

## 3. Task Collection

**Purpose**: Core work items and to-dos.

**Schema**:
```javascript
{
  _id: ObjectId,
  userId: ObjectId (ref: "User", indexed),
  title: String (required, max: 200),
  description: String (max: 1000),
  completed: Boolean (default: false),
  priority: String (enum: "low", "medium", "high"),
  dueDate: Date,
  categories: [ObjectId] (ref: "Category"),
  trackId: ObjectId (ref: "Track"),
  trackLevel: Number,
  createdAt: Date,
  updatedAt: Date
}
```

**Key Fields**:
- `completed`: Task status
- `priority`: Urgency level
- `trackId`, `trackLevel`: Goal tracking
- `createdAt`: Task creation time
- `updatedAt`: Last modified (completion time if completed)

**Indexes**:
- `(userId, completed)`
- `(userId, dueDate)`

---

## 4. Track Collection

**Purpose**: Goal/project containers with progression levels.

**Schema**:
```javascript
{
  _id: ObjectId,
  userId: ObjectId (ref: "User", indexed),
  name: String (default: "Focus"),
  description: String,
  status: String (enum: "active", "completed", "archived"),
  currentLevel: Number,
  targetLevel: Number (default: 5),
  levels: [{
    title: String,
    description: String,
    focusGoal: String,
    levelNumber: Number,
    completed: Boolean,
    completedAt: Date
  }],
  completedAt: Date,
  createdAt: Date,
  updatedAt: Date
}
```

**Key Fields**:
- `currentLevel`: Progress indicator
- `status`: Track state
- `levels`: Embedded progression data


---

## 5. Category Collection

**Purpose**: Task tagging and organization.

**Schema**:
```javascript
{
  _id: ObjectId,
  name: String (required, max: 50),
  description: String (max: 200),
  color: String (hex format),
  icon: String,
  userId: ObjectId (ref: "User", indexed),
  tasks: [ObjectId] (ref: "Task"),
  createdAt: Date,
  updatedAt: Date
}
```

**Unique Constraint**: `(userId, name)`


---

## 6. Challenge Collection

**Purpose**: Gamified quests and missions.

**Schema**:
```javascript
{
  _id: ObjectId,
  userId: ObjectId (ref: "User", indexed),
  title: String,
  description: String,
  difficulty: String (enum: "easy", "medium", "hard"),
  category: String (enum: "productivity", "wellness", "learning", "social", "creativity", "fitness"),
  status: String (enum: "pending", "accepted", "active", "completed", "skipped", "expired"),
  weekOf: Date (indexed),
  isTimed: Boolean,
  durationMinutes: Number,
  startedAt: Date,
  completedAt: Date,
  xpAwarded: Number,
  createdAt: Date,
  updatedAt: Date
}
```

**Key Fields**:
- `difficulty`: Challenge complexity
- `status`: Challenge lifecycle
- `xpAwarded`: Gamification reward
- `completedAt`: Completion timestamp

---

## 7. Gamification Collection

**Purpose**: User progression and achievement tracking.

**Schema**:
```javascript
{
  _id: ObjectId,
  userId: ObjectId (ref: "User", unique),
  xp: Number (default: 0),
  level: Number (default: 1),
  totalTasksCompleted: Number (default: 0),
  totalChallengesCompleted: Number (default: 0),
  currentStreak: Number (default: 0),
  longestStreak: Number (default: 0),
  lastActiveDate: Date,
  badges: [{
    id: String,
    name: String,
    description: String,
    icon: String,
    earnedAt: Date,
    category: String
  }],
  weeklyXP: Number,
  weeklyTasksCompleted: Number,
  weekStartDate: Date,
  createdAt: Date,
  updatedAt: Date
}
```

**Key Fields**:
- `xp`, `level`: Progression metrics
- `totalTasksCompleted`: Lifetime counter
- `currentStreak`, `longestStreak`: Engagement metrics
- `badges`: Achievement array

---

## 8. Reflection Collection

**Purpose**: Daily journal entries.

**Schema**:
```javascript
{
  _id: ObjectId,
  userId: ObjectId (ref: "User", indexed),
  text: String,
  mood: String,
  forDate: Date (indexed),
  createdAt: Date,
  updatedAt: Date
}
```

---

## Relationships Diagram

```
User (1) ──── (1) Profile
  │
  ├── (1) ──── (1) Gamification
  │
  ├── (1) ──── (*) Task
  │                 │
  │                 └── (*) ──── (*) Category
  │
  ├── (1) ──── (*) Track
  │                 │
  │                 └── Task.trackId references Track._id
  │
  ├── (1) ──── (*) Challenge
  │
  └── (1) ──── (*) Reflection
```

---

## Collections Prioritized for BI Analysis

### Tier 1 (Critical - Must Include):
1. **Task** - Primary transactional data
2. **User** - User dimension
3. **Gamification** - Engagement metrics
4. **Track** - Goal tracking

### Tier 2 (High Value):
5. **Challenge** - Gamification events
6. **Category** - Task classification

### Tier 3 (Optional):
7. **Profile** - User segmentation
8. **Reflection** - Engagement indicator

---

## Data Types Summary

| Field Type | Examples | BI Usage |
|------------|----------|----------|
| ObjectId | _id, userId, trackId | Keys and relationships |
| String | name, title, status | Dimensions and categories |
| Number | xp, level, priority | Measures and metrics |
| Boolean | completed, isTimed | Flags and filters |
| Date | createdAt, completedAt | Time dimensions |
| Array | categories, badges | Many-to-many relationships |
| Embedded Object | settings, productivity | Nested attributes |

