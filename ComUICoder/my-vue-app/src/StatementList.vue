<template>
  <div class="statement-list">
    <div v-for="(item, index) in items" :key="index" class="statement-item">
      <div class="icon"></div>
      <p class="text">{{ item.text }}</p>
    </div>
  </div>
</template>

<script>
export default {
  name: 'StatementList',
  props: {
    items: {
      type: Array,
      required: true,
      default: () => []
    }
  }
};
</script>

<style scoped>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400&display=swap');

.statement-list {
  font-family: 'Inter', sans-serif;
  width: 100%;
}

.statement-item {
  display: grid;
  grid-template-columns: auto 1fr;
  align-items: start;
  gap: 20px;
  padding: 32px 0;
  border-bottom: 1px solid #E5E7EB;
}

.statement-list .statement-item:first-child {
  padding-top: 0;
}

.statement-list .statement-item:last-child {
  border-bottom: none;
  padding-bottom: 0;
}

.icon {
  width: 16px;
  height: 16px;
  background-color: #DDE1E6;
  margin-top: 7px;
}

.text {
  margin: 0;
  font-size: 20px;
  line-height: 1.6;
  color: #374151;
}
</style>