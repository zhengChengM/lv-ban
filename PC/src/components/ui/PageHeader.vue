<template>
  <div class="page-head">
    <div class="page-head__titles">
      <p v-if="eyebrow" class="eyebrow">{{ eyebrow }}</p>
      <div class="page-head__title-row">
        <h1 class="page-head__title">{{ title }}</h1>
        <slot name="badge" />
      </div>
      <p v-if="desc" class="page-head__desc">{{ desc }}</p>
    </div>
    <div v-if="$slots.default" class="page-head__actions">
      <slot />
    </div>
  </div>
</template>

<script setup>
defineProps({
  eyebrow: { type: String, default: '' },
  title: { type: String, required: true },
  desc: { type: String, default: '' }
})
</script>

<style scoped>
.page-head {
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
  gap: 20px;
  flex-wrap: wrap;
  margin-bottom: 20px;
}

.page-head__title-row {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-top: 4px;
}

.page-head__title {
  font-size: 25px;
  font-weight: 600;
  letter-spacing: -0.01em;
  line-height: 1.3;
}

.page-head__desc {
  margin-top: 6px;
  font-size: 12.5px;
  color: var(--muted);
}

.page-head__actions {
  display: flex;
  align-items: center;
  gap: 9px;
  padding-bottom: 2px;
}
</style>
