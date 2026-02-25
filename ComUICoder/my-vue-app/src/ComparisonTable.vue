<template>
  <div class="comparison-container">
    <h2 class="title">{{ title }}</h2>
    <div class="comparison-table">
      <div class="table-header">
        <div class="header-item"></div>
        <div v-for="(column, index) in columns" :key="index" class="header-item column-header" :class="{ 'highlighted': index === highlightedColumnIndex }">
          {{ column.name }}
        </div>
      </div>
      <div v-for="row in rows" :key="row.feature" class="table-row">
        <div class="cell feature-cell">{{ row.feature }}</div>
        <div v-for="(value, index) in row.values" :key="index" class="cell value-cell" :class="{ 'highlighted': index === highlightedColumnIndex }">
          {{ value }}
        </div>
      </div>
    </div>
    <button class="cta-button">{{ buttonText }}</button>
  </div>
</template>

<script>
export default {
  name: "ComparisonTable",
  props: {
    title: {
      type: String,
      required: true,
    },
    columns: {
      type: Array,
      required: true,
      validator: (value) => value.every(item => typeof item.name === 'string'),
    },
    rows: {
      type: Array,
      required: true,
      validator: (value) => value.every(item => typeof item.feature === 'string' && Array.isArray(item.values)),
    },
    buttonText: {
      type: String,
      required: true,
    },
    highlightedColumnIndex: {
      type: Number,
      default: 0,
    },
  },
};
</script>

<style scoped>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700&display=swap');

.comparison-container {
  font-family: 'Inter', sans-serif;
  text-align: center;
  padding: 40px 20px;
  background-color: #F7FAFC;
  display: flex;
  flex-direction: column;
  align-items: center;
}

.title {
  font-size: 36px;
  font-weight: 700;
  color: #3C1B6D;
  margin-bottom: 40px;
}

.comparison-table {
  width: 100%;
  max-width: 900px;
  margin-bottom: 40px;
}

.table-header,
.table-row {
  display: grid;
  grid-template-columns: 1fr 2fr 2fr;
  align-items: center;
}

.table-row {
  border-top: 1px solid #E2E8F0;
}

.header-item,
.cell {
  padding: 20px;
  text-align: left;
}

.column-header {
  font-weight: 700;
  color: #4A5568;
}

.header-item.highlighted {
  color: #2D3748;
}

.feature-cell {
  font-weight: 600;
  color: #4A5568;
}

.value-cell {
  color: #4A5568;
}

.cell.highlighted,
.header-item.highlighted {
  background-color: #E6F7F5;
}

.cta-button {
  background-color: #1D4ED8;
  color: white;
  border: none;
  border-radius: 8px;
  padding: 16px 32px;
  font-size: 16px;
  font-weight: 600;
  cursor: pointer;
  transition: background-color 0.3s ease;
}

.cta-button:hover {
  background-color: #2563EB;
}
</style>