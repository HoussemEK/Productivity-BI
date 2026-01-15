const mongoose = require('mongoose');
const fs = require('fs');
const path = require('path');
require('dotenv').config();

// Import models
const User = require('../../../server/models/User').default;
const Task = require('../../../server/models/Task').default;
const Track = require('../../../server/models/Track').default;
const Gamification = require('../../../server/models/Gamification').default;
const Challenge = require('../../../server/models/Challenge').default;

const OUTPUT_DIR = path.join(__dirname, '../raw-data');

// Helper: Convert array of objects to CSV string
function toCSV(data, fields) {
  const header = fields.join(',');
  const rows = data.map(item => {
    return fields.map(field => {
      let val = item[field];
      if (val instanceof Date) {
        val = val.toISOString();
      } else if (typeof val === 'string') {
        // Escape quotes and wrap in quotes if contains comma
        val = val.replace(/"/g, '""');
        if (val.includes(',') || val.includes('\n')) val = `"${val}"`;
      } else if (val === null || val === undefined) {
        val = '';
      }
      return val;
    }).join(',');
  });
  return [header, ...rows].join('\n');
}

async function exportCollection(Model, filename, fields) {
  console.log(`Exporting ${filename}...`);
  const data = await Model.find({}).lean();
  const csv = toCSV(data, fields);
  fs.writeFileSync(path.join(OUTPUT_DIR, filename), csv);
  console.log(`✓ Exported ${data.length} records to ${filename}`);
}

async function main() {
  try {
    const mongoUri = process.env.MONGODB_URI || 'mongodb://localhost:27017/direction';
    await mongoose.connect(mongoUri);
    console.log('✓ Connected to MongoDB\n');

    if (!fs.existsSync(OUTPUT_DIR)) {
      fs.mkdirSync(OUTPUT_DIR, { recursive: true });
    }

    await exportCollection(User, 'users.csv', ['_id', 'name', 'email', 'createdAt', 'updatedAt']);
    await exportCollection(Task, 'tasks.csv', ['_id', 'userId', 'title', 'completed', 'priority', 'trackId', 'trackLevel', 'createdAt', 'updatedAt']);
    await exportCollection(Track, 'tracks.csv', ['_id', 'userId', 'name', 'status', 'currentLevel', 'targetLevel', 'createdAt', 'completedAt']);
    await exportCollection(Gamification, 'gamification.csv', ['_id', 'userId', 'xp', 'level', 'totalTasksCompleted', 'totalChallengesCompleted', 'currentStreak', 'longestStreak']);
    await exportCollection(Challenge, 'challenges.csv', ['_id', 'userId', 'title', 'difficulty', 'category', 'status', 'xpAwarded', 'createdAt', 'completedAt']);

    console.log('\n✅ All exports complete!');
    process.exit(0);
  } catch (error) {
    console.error('❌ Error:', error);
    process.exit(1);
  }
}

main();
