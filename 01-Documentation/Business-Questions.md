# Business Questions & Key Metrics

This document outlines the core business questions and metrics that the **Project Direction** BI dashboard aims to answer. These will drive the design of the Star Schema and Power BI visualizations.

---

## 1. Task Productivity Analysis

### Business Questions:
- What is the overall task completion rate (Completed vs. Total)?
- Does task priority (High/Medium/Low) significantly impact completion time?
- Which days of the week are users most productive (completing the most tasks)?
- Is there a "productivity spike" at specific times of the month?

### Key Metrics:
- **Total Tasks**: Count of all tasks created.
- **Completion Rate %**: `(Completed Tasks / Total Tasks) * 100`.
- **Avg Time to Complete**: `Average(completedAt - createdAt)`.
- **Tasks by Priority**: Distribution of high, medium, and low priority tasks.

---

## 2. Goal (Track) Progression Analysis

### Business Questions:
- Which Tracks are most popular among users?
- What is the average completion rate per Track?
- How long does it take an average user to progress between Track levels?
- Which Tracks have the highest "abandonment" rate (active for >30 days without progress)?

### Key Metrics:
- **Active Tracks**: Count of tracks with "active" status.
- **Completed Tracks**: Count of tracks where `currentLevel == targetLevel`.
- **Avg Levels Completed**: Average progression depth across all tracks.
- **Track Status Distribution**: Pie chart of active vs. completed vs. archived tracks.

---

## 3. Gamification & Engagement Analysis

### Business Questions:
- Is there a correlation between User Level (XP) and Task Completion rate?
- Do users with higher "Current Streaks" complete more high-priority tasks?
- Which Challenge categories (Wellness, Productivity, etc.) have the highest engagement?
- What is the distribution of Badges across the user base?

### Key Metrics:
- **Total XP Earned**: Sum of all XP across users.
- **Avg Streak Length**: Mean of `currentStreak`.
- **Engagement Score**: A combined metric of (Tasks + Challenges + Reflecions) per user.
- **Challenge Success Rate %**: `(Completed Challenges / Total Challenges Created) * 100`.

---

## 4. User Segmentation

### Business Questions:
- Who are the "Power Users" (Top 5% by XP or Task completion)?
- How does registration date (User Tenure) affect daily productivity?
- What are the characteristics of users with a 10+ day streak?

### Key Metrics:
- **Active Monthly Users**: Count of users with activity in the last 30 days.
- **XP per User Tenure**: `Total XP / Days since registration`.

---

## 5. Dashboard Visual Mapping

| Visual Type | Metric / Dimension | Purpose |
|-------------|--------------------|---------|
| KPI Cards | Total Tasks, Avg XP, Active Users | High-level summary |
| Line Chart | Tasks Completed Over Time | Trend analysis |
| Bar Chart | Completion Rate by Track | Comparison of goals |
| Pie Chart | Tasks by Priority | Distribution analysis |
| Heatmap | Task Completion by Day of Week | Productivity patterns |
| Matrix | User Leaderboard (XP, Streaks) | Engagement overview |
