<script setup lang="ts">
onErrorCaptured((err: unknown) => {
  console.error('[App Error]', err)
  uni.showToast({ title: '页面出错，请重试', icon: 'none', duration: 2000 })
  return false
})
</script>

<template>
  <view></view>
</template>