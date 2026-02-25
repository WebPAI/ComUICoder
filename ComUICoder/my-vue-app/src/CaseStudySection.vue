<template>
  <div class="case-study-container">
    <h1 v-html="title"></h1>
    <p class="subtitle" v-html="subtitle"></p>
    <p class="intro-text">{{ introText }}</p>
    <ul class="achievements-list">
      <li v-for="(achievement, index) in achievements" :key="index" class="achievement-item">
        <span class="icon"></span>
        <span class="text" v-html="achievement"></span>
      </li>
    </ul>
  </div>
</template>

<script>
export default {
  name: 'CaseStudySection',
  props: {
    title: {
      type: String,
      required: true,
    },
    subtitle: {
      type: String,
      required: true,
    },
    introText: {
      type: String,
      required: true,
    },
    achievements: {
      type: Array,
      required: true,
    },
  },
};
</script>

<style scoped>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;700&display=swap');

.case-study-container {
  font-family: 'Inter', sans-serif;
  background-color: #ffffff;
  max-width: 900px;
  margin: 0 auto;
}

h1 {
  font-size: 48px;
  font-weight: 700;
  color: #2F0F5D;
  line-height: 1.2;
  margin-bottom: 30px;
}

.subtitle {
  font-size: 18px;
  color: #212529;
  line-height: 1.6;
  margin-bottom: 30px;
}

.subtitle :deep(b) {
  font-weight: 700;
}

.intro-text {
  font-size: 18px;
  color: #212529;
  line-height: 1.6;
  margin-bottom: 30px;
}

.achievements-list {
  list-style: none;
  padding: 0;
  margin: 0;
}

.achievement-item {
  display: flex;
  align-items: center;
  border: 1px solid #E0E7FF;
  border-radius: 8px;
  padding: 20px;
  margin-bottom: 16px;
  background-color: #fff;
}

.achievement-item:last-child {
  margin-bottom: 0;
}

.icon {
  width: 20px;
  height: 20px;
  background-color: #E9E9E9;
  margin-right: 20px;
  flex-shrink: 0;
}

.text {
  font-size: 18px;
  color: #212529;
}

.text :deep(b) {
  font-weight: 700;
}
</style>