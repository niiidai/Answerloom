<script setup>
import { computed, reactive, ref } from 'vue'

const props = defineProps({
  products: { type: Array, required: true },
  catalogLoading: Boolean,
  catalogError: { type: String, default: '' },
  firstProductHref: { type: String, default: '' },
})
const emit = defineEmits(['retry'])

const search = ref('')
const category = ref('')
const failedImages = reactive(new Set())
const money = new Intl.NumberFormat('en-US', { style: 'currency', currency: 'USD' })

const categories = computed(() => [
  ...new Set(props.products.map((product) => product.category).filter(Boolean)),
].sort())

const visibleProducts = computed(() => {
  const term = search.value.trim().toLowerCase()
  return props.products.filter((product) =>
    (!category.value || product.category === category.value) &&
    (!term || [product.name, product.category, String(product.product_id)]
      .some((value) => value?.toLowerCase().includes(term))),
  )
})

</script>

<template>
  <main class="shell">
    <section class="hero" aria-labelledby="hero-title">
      <div class="hero-copy">
        <h1 id="hero-title">Smarter Gear. <br>Smarter Living.</h1>
        <p></p>
        <a class="hero-action" href="#catalog">Explore catalog <span aria-hidden="true">↓</span></a>
      </div>
      <dl v-if="products.length" class="hero-stats">
        <div><dt>Products</dt><dd>{{ products.length }}</dd></div>
        <div><dt>Categories</dt><dd>{{ categories.length }}</dd></div>
      </dl>
    </section>

    <section id="catalog" class="catalog" aria-labelledby="catalog-title">
      <div class="catalog-heading">
        <div>
          <h2 id="catalog-title">Explore products</h2>
          <p v-if="!catalogLoading && !catalogError" aria-live="polite">
            {{ visibleProducts.length }} of {{ products.length }} products
          </p>
        </div>
        <div class="filters">
          <label class="search-field">
            <span class="sr-only">Search products</span>
            <input v-model="search" type="search" placeholder="Search name or product ID" />
          </label>
          <label>
            <span class="sr-only">Product category</span>
            <select v-model="category">
              <option value="">All categories</option>
              <option v-for="item in categories" :key="item" :value="item">{{ item }}</option>
            </select>
          </label>
        </div>
      </div>

      <p v-if="catalogLoading" class="catalog-message" role="status">Loading products…</p>
      <div v-else-if="catalogError" class="catalog-message" role="alert">
        <p>{{ catalogError }}</p>
        <button class="secondary" type="button" @click="emit('retry')">Try again</button>
      </div>
      <div v-else-if="!visibleProducts.length" class="catalog-message">
        <p>No products match your search.</p>
        <button class="secondary" type="button" @click="search = ''; category = ''">Clear filters</button>
      </div>
      <div v-else class="product-grid">
        <article v-for="product in visibleProducts" :key="product.product_id" class="product-card">
          <div class="product-image">
            <img
              v-if="product.image_url && !failedImages.has(product.product_id)"
              :src="product.image_url"
              :alt="product.name"
              loading="lazy"
              referrerpolicy="no-referrer"
              @error="failedImages.add(product.product_id)"
            />
            <span v-else class="image-fallback">Image unavailable</span>
          </div>
          <div class="product-body">
            <p v-if="product.category" class="category">{{ product.category }}</p>
            <h3>
              <a v-if="product.product_id === products[0].product_id" class="product-link" :href="firstProductHref">
                {{ product.name }}
              </a>
              <template v-else>{{ product.name }}</template>
            </h3>
            <div class="product-facts">
              <div>
                <strong>{{ money.format(product.unit_price) }}</strong>
                <span v-if="product.quantity_per_unit" class="pack-size">{{ product.quantity_per_unit }}</span>
              </div>
              <span>{{ product.units_in_stock > 0 ? `${product.units_in_stock} in stock` : 'Out of stock' }}</span>
            </div>
          </div>
        </article>
      </div>
    </section>
  </main>
</template>
