<script setup>
import { computed, onMounted, onUnmounted, ref } from 'vue'

import CatalogView from './CatalogView.vue'
import ChatWidget from './ChatWidget.vue'
import ProductDetail from './ProductDetail.vue'
import { responseJson } from './api.js'

const products = ref([])
const currentHash = ref(window.location.hash)
const detailRoute = computed(() => currentHash.value.startsWith('#/products/'))
const firstProduct = computed(() => products.value[0])
const firstProductHref = computed(() => firstProduct.value ? productUrl(firstProduct.value) : '')
const detailProduct = computed(() =>
  currentHash.value === firstProductHref.value ? firstProduct.value : null,
)
const catalogLoading = ref(true)
const catalogError = ref('')

async function loadCatalog() {
  catalogLoading.value = true
  catalogError.value = ''
  try {
    products.value = await responseJson(await fetch('/api/products'))
  } catch {
    catalogError.value = 'The catalog is temporarily unavailable.'
  } finally {
    catalogLoading.value = false
  }
}

function productUrl(product) {
  return `#/products/${product.product_id}`
}

function updateRoute() {
  currentHash.value = window.location.hash
  if (detailRoute.value) window.scrollTo(0, 0)
}

onMounted(() => {
  window.addEventListener('hashchange', updateRoute)
  void loadCatalog()
})
onUnmounted(() => window.removeEventListener('hashchange', updateRoute))
</script>

<template>
  <header class="topbar">
    <div class="shell topbar-content">
      <a class="brand" href="#catalog"><span class="brand-mark" aria-hidden="true">H</span>HappySmartHome</a>
    </div>
  </header>

  <main v-if="detailRoute" class="shell">
    <ProductDetail v-if="detailProduct" :key="detailProduct.product_id" :product="detailProduct" />
    <section v-else class="detail-state">
      <a href="#catalog">&larr; Back to catalog</a>
      <p v-if="catalogLoading" role="status">Loading product&hellip;</p>
      <div v-else-if="catalogError" role="alert">
        <p>{{ catalogError }}</p>
        <button class="secondary" type="button" @click="loadCatalog">Try again</button>
      </div>
      <p v-else>Product details are unavailable.</p>
    </section>
  </main>

  <CatalogView
    v-show="!detailRoute"
    :products="products"
    :catalog-loading="catalogLoading"
    :catalog-error="catalogError"
    :first-product-href="firstProductHref"
    @retry="loadCatalog"
  />
  <ChatWidget />
</template>
