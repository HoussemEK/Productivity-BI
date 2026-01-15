const { faker } = require('@faker-js/faker');
const mongoose = require('mongoose');
require('dotenv').config();

// Import models
const User = require('../../../server/models/User').default;
const Profile = require('../../../server/models/Profile').default;
const Task = require('../../../server/models/Task').default;
const Track = require('../../../server/models/Track').default;
const Category = require('../../../server/models/Category').default;
const Challenge = require('../../../server/models/Challenge').default;
const Gamification = require('../../../server/models/Gamification').default;
const Reflection = require('../../../server/models/Reflection').default;

// Configuration
const CONFIG = {
  USERS_COUNT: 50,
  TASKS_PER_USER: { min: 20, max: 100 },
  TRACKS_PER_USER: { min: 2, max: 5 },
  CATEGORIES_PER_USER: { min: 3, max: 8 },
  CHALLENGES_PER_USER: { min: 5, max: 20 },
  REFLECTIONS_PER_USER: { min: 10, max: 50 },
  HISTORICAL_DAYS: 180, // 6 months of historical data
};

// Helper: Random date within range
function randomDate(start, end) {
  return new Date(start.getTime() + Math.random() * (end.getTime() - start.getTime()));
}

// Helper: Random integer
function randomInt(min, max) {
  return Math.floor(Math.random() * (max - min + 1)) + min;
}

// Helper: Random element from array
function randomElement(arr) {
  return arr[Math.floor(Math.random() * arr.length)];
}

// Helper: Random boolean with probability
function randomBoolean(probability = 0.5) {
  return Math.random() < probability;
}

async function generateUsers() {
  console.log('Generating users...');
  const users = [];
  
  for (let i = 0; i < CONFIG.USERS_COUNT; i++) {
    const registrationDate = randomDate(
      new Date(Date.now() - CONFIG.HISTORICAL_DAYS * 24 * 60 * 60 * 1000),
      new Date()
    );
    
    const user = new User({
      email: faker.internet.email().toLowerCase(),
      passwordHash: 'password123', // Will be hashed by pre-save hook
      name: faker.person.fullName(),
      settings: {
        gamificationEnabled: randomBoolean(0.9),
        challengeFrequency: randomElement(['daily', 'weekly', 'off']),
      },
      createdAt: registrationDate,
      updatedAt: registrationDate,
    });
    
    await user.save();
    users.push(user);
    
    // Create associated profile
    const profile = new Profile({
      userId: user._id,
      bio: randomBoolean(0.6) ? faker.person.bio() : '',
      timezone: faker.location.timeZone(),
      dateFormat: randomElement(['MM/DD/YYYY', 'DD/MM/YYYY', 'YYYY-MM-DD']),
      weekStartsOn: randomElement(['sunday', 'monday']),
      notifications: {
        email: randomBoolean(0.7),
        push: randomBoolean(0.4),
        dailyReminder: randomBoolean(0.6),
        weeklyDigest: randomBoolean(0.5),
      },
      productivity: {
        dailyGoal: randomInt(3, 15),
        focusSessionMinutes: randomElement([15, 25, 30, 45, 60]),
        breakMinutes: randomElement([5, 10, 15]),
      },
      createdAt: registrationDate,
      updatedAt: registrationDate,
    });
    
    await profile.save();
    
    // Create gamification record
    const daysSinceRegistration = Math.floor((Date.now() - registrationDate.getTime()) / (24 * 60 * 60 * 1000));
    const totalTasks = randomInt(0, daysSinceRegistration * 2);
    const totalChallenges = randomInt(0, Math.floor(daysSinceRegistration / 7));
    
    const gamification = new Gamification({
      userId: user._id,
      xp: totalTasks * 15 + totalChallenges * 50,
      level: Math.floor(Math.sqrt(totalTasks * 15 + totalChallenges * 50) / 10) + 1,
      totalTasksCompleted: totalTasks,
      totalChallengesCompleted: totalChallenges,
      currentStreak: randomInt(0, 30),
      longestStreak: randomInt(0, 60),
      lastActiveDate: randomDate(new Date(Date.now() - 7 * 24 * 60 * 60 * 1000), new Date()),
      weeklyXP: randomInt(0, 500),
      weeklyTasksCompleted: randomInt(0, 30),
      createdAt: registrationDate,
      updatedAt: new Date(),
    });
    
    await gamification.save();
  }
  
  console.log(`✓ Created ${users.length} users with profiles and gamification`);
  return users;
}

async function generateTracks(users) {
  console.log('Generating tracks...');
  const tracks = [];
  
  for (const user of users) {
    const trackCount = randomInt(CONFIG.TRACKS_PER_USER.min, CONFIG.TRACKS_PER_USER.max);
    
    for (let i = 0; i < trackCount; i++) {
      const targetLevel = randomInt(3, 7);
      const currentLevel = randomInt(1, targetLevel);
      const createdDate = randomDate(user.createdAt, new Date());
      
      // Generate levels
      const levels = [];
      for (let lvl = 1; lvl <= targetLevel; lvl++) {
        const isCompleted = lvl < currentLevel;
        levels.push({
          title: `Level ${lvl}: ${faker.company.catchPhrase()}`,
          description: faker.lorem.sentence(),
          focusGoal: faker.lorem.words(3),
          levelNumber: lvl,
          completed: isCompleted,
          completedAt: isCompleted ? randomDate(createdDate, new Date()) : null,
        });
      }
      
      const track = new Track({
        userId: user._id,
        name: faker.company.buzzNoun(),
        description: faker.lorem.paragraph(),
        status: currentLevel >= targetLevel ? 'completed' : randomElement(['active', 'active', 'active', 'archived']),
        currentLevel,
        targetLevel,
        levels,
        completedAt: currentLevel >= targetLevel ? randomDate(createdDate, new Date()) : null,
        createdAt: createdDate,
        updatedAt: new Date(),
      });
      
      await track.save();
      tracks.push(track);
    }
  }
  
  console.log(`✓ Created ${tracks.length} tracks`);
  return tracks;
}

async function generateCategories(users) {
  console.log('Generating categories...');
  const categories = [];
  const categoryNames = ['Work', 'Personal', 'Urgent', 'Learning', 'Health', 'Finance', 'Home', 'Projects', 'Ideas', 'Shopping'];
  const icons = ['📊', '🏠', '🔥', '📚', '💪', '💰', '🏡', '🎯', '💡', '🛒'];
  
  for (const user of users) {
    const categoryCount = randomInt(CONFIG.CATEGORIES_PER_USER.min, CONFIG.CATEGORIES_PER_USER.max);
    const selectedCategories = faker.helpers.shuffle(categoryNames).slice(0, categoryCount);
    
    for (let i = 0; i < selectedCategories.length; i++) {
      const category = new Category({
        name: selectedCategories[i],
        description: faker.lorem.sentence(),
        color: faker.color.rgb(),
        icon: icons[categoryNames.indexOf(selectedCategories[i])],
        userId: user._id,
        tasks: [], // Will be populated when creating tasks
        createdAt: randomDate(user.createdAt, new Date()),
        updatedAt: new Date(),
      });
      
      await category.save();
      categories.push(category);
    }
  }
  
  console.log(`✓ Created ${categories.length} categories`);
  return categories;
}

async function generateTasks(users, tracks, categories) {
  console.log('Generating tasks...');
  let taskCount = 0;
  
  for (const user of users) {
    const userTracks = tracks.filter(t => t.userId.toString() === user._id.toString());
    const userCategories = categories.filter(c => c.userId.toString() === user._id.toString());
    const tasksToCreate = randomInt(CONFIG.TASKS_PER_USER.min, CONFIG.TASKS_PER_USER.max);
    
    for (let i = 0; i < tasksToCreate; i++) {
      const createdDate = randomDate(user.createdAt, new Date());
      const isCompleted = randomBoolean(0.6); // 60% completion rate
      const priority = randomElement(['low', 'medium', 'high']);
      
      // 70% of tasks are linked to a track
      const linkedToTrack = randomBoolean(0.7) && userTracks.length > 0;
      const track = linkedToTrack ? randomElement(userTracks) : null;
      
      // 50% of tasks have categories
      const hasCategories = randomBoolean(0.5) && userCategories.length > 0;
      const taskCategories = hasCategories 
        ? faker.helpers.shuffle(userCategories).slice(0, randomInt(1, 3)).map(c => c._id)
        : [];
      
      const task = new Task({
        userId: user._id,
        title: faker.lorem.sentence(),
        description: randomBoolean(0.7) ? faker.lorem.paragraph() : '',
        completed: isCompleted,
        priority,
        dueDate: randomBoolean(0.4) ? randomDate(createdDate, new Date(Date.now() + 30 * 24 * 60 * 60 * 1000)) : null,
        categories: taskCategories,
        trackId: track ? track._id : null,
        trackLevel: track ? randomInt(1, track.currentLevel) : null,
        createdAt: createdDate,
        updatedAt: isCompleted ? randomDate(createdDate, new Date()) : createdDate,
      });
      
      await task.save();
      
      // Update category tasks array
      if (taskCategories.length > 0) {
        await Category.updateMany(
          { _id: { $in: taskCategories } },
          { $addToSet: { tasks: task._id } }
        );
      }
      
      taskCount++;
    }
  }
  
  console.log(`✓ Created ${taskCount} tasks`);
}

async function generateChallenges(users) {
  console.log('Generating challenges...');
  let challengeCount = 0;
  
  const challengeCategories = ['productivity', 'wellness', 'learning', 'social', 'creativity', 'fitness'];
  const difficulties = ['easy', 'medium', 'hard'];
  
  for (const user of users) {
    const challengesToCreate = randomInt(CONFIG.CHALLENGES_PER_USER.min, CONFIG.CHALLENGES_PER_USER.max);
    
    for (let i = 0; i < challengesToCreate; i++) {
      const createdDate = randomDate(user.createdAt, new Date());
      const difficulty = randomElement(difficulties);
      const isTimed = randomBoolean(0.4);
      const status = randomElement(['pending', 'accepted', 'active', 'completed', 'completed', 'skipped', 'expired']);
      
      let startedAt = null;
      let completedAt = null;
      let xpAwarded = 0;
      
      if (['active', 'completed'].includes(status)) {
        startedAt = randomDate(createdDate, new Date());
      }
      
      if (status === 'completed') {
        completedAt = randomDate(startedAt || createdDate, new Date());
        xpAwarded = difficulty === 'easy' ? 25 : difficulty === 'medium' ? 50 : 100;
        if (isTimed) xpAwarded = Math.floor(xpAwarded * 1.5);
      }
      
      const challenge = new Challenge({
        userId: user._id,
        title: faker.lorem.sentence(),
        description: faker.lorem.paragraph(),
        difficulty,
        category: randomElement(challengeCategories),
        status,
        weekOf: new Date(createdDate.getFullYear(), createdDate.getMonth(), createdDate.getDate() - createdDate.getDay()),
        isTimed,
        durationMinutes: isTimed ? randomElement([15, 30, 60, 120]) : null,
        startedAt,
        completedAt,
        xpAwarded,
        createdAt: createdDate,
        updatedAt: completedAt || startedAt || createdDate,
      });
      
      await challenge.save();
      challengeCount++;
    }
  }
  
  console.log(`✓ Created ${challengeCount} challenges`);
}

async function generateReflections(users) {
  console.log('Generating reflections...');
  let reflectionCount = 0;
  
  const moods = ['😊', '😐', '😔', '😄', '😤', '😌', '🤔', '😴'];
  
  for (const user of users) {
    const reflectionsToCreate = randomInt(CONFIG.REFLECTIONS_PER_USER.min, CONFIG.REFLECTIONS_PER_USER.max);
    
    for (let i = 0; i < reflectionsToCreate; i++) {
      const forDate = randomDate(user.createdAt, new Date());
      
      const reflection = new Reflection({
        userId: user._id,
        text: faker.lorem.paragraphs(randomInt(1, 3)),
        mood: randomElement(moods),
        forDate,
        createdAt: forDate,
        updatedAt: forDate,
      });
      
      await reflection.save();
      reflectionCount++;
    }
  }
  
  console.log(`✓ Created ${reflectionCount} reflections`);
}

async function main() {
  try {
    console.log('🚀 Starting data generation...\n');
    
    // Connect to MongoDB
    const mongoUri = process.env.MONGODB_URI || 'mongodb://localhost:27017/direction';
    await mongoose.connect(mongoUri);
    console.log('✓ Connected to MongoDB\n');
    
    // Clear existing data (optional - comment out if you want to keep existing data)
    console.log('⚠️  Clearing existing data...');
    await User.deleteMany({});
    await Profile.deleteMany({});
    await Task.deleteMany({});
    await Track.deleteMany({});
    await Category.deleteMany({});
    await Challenge.deleteMany({});
    await Gamification.deleteMany({});
    await Reflection.deleteMany({});
    console.log('✓ Cleared existing data\n');
    
    // Generate data
    const users = await generateUsers();
    const tracks = await generateTracks(users);
    const categories = await generateCategories(users);
    await generateTasks(users, tracks, categories);
    await generateChallenges(users);
    await generateReflections(users);
    
    // Summary
    console.log('\n✅ Data generation complete!');
    console.log('\nSummary:');
    console.log(`  Users: ${await User.countDocuments()}`);
    console.log(`  Profiles: ${await Profile.countDocuments()}`);
    console.log(`  Tasks: ${await Task.countDocuments()}`);
    console.log(`  Tracks: ${await Track.countDocuments()}`);
    console.log(`  Categories: ${await Category.countDocuments()}`);
    console.log(`  Challenges: ${await Challenge.countDocuments()}`);
    console.log(`  Gamification: ${await Gamification.countDocuments()}`);
    console.log(`  Reflections: ${await Reflection.countDocuments()}`);
    
    process.exit(0);
  } catch (error) {
    console.error('❌ Error:', error);
    process.exit(1);
  }
}

main();
