<script setup>
import { computed, ref } from 'vue'

const props = defineProps({ product: { type: Object, required: true } })
const checkout = ref(null)
const imageFailed = ref(false)
const money = new Intl.NumberFormat('en-US', { style: 'currency', currency: 'USD' })
const price = computed(() => money.format(props.product.unit_price))
const inStock = computed(() => props.product.units_in_stock > 0)
</script>

<template>
  <section class="product-detail" aria-labelledby="product-title">
    <nav class="product-breadcrumb" aria-label="Catalog">
      <a href="#catalog">&larr; Back to catalog</a>
      <span v-if="product.category">{{ product.category }}</span>
    </nav>

    <div class="detail-grid">
      <div class="detail-image">
        <img
          v-if="product.image_url && !imageFailed"
          :src="product.image_url"
          :alt="product.name"
          referrerpolicy="no-referrer"
          @error="imageFailed = true"
        />
        <span v-else class="image-fallback">Image unavailable</span>
      </div>

      <div class="detail-info">
        <h1 id="product-title">{{ product.name }}</h1>
        <dl class="detail-specs">
          <div><dt>Product ID</dt><dd>{{ product.product_id }}</dd></div>
          <div v-if="product.category"><dt>Category</dt><dd>{{ product.category }}</dd></div>
          <div v-if="product.quantity_per_unit"><dt>Package</dt><dd>{{ product.quantity_per_unit }}</dd></div>
        </dl>
      </div>

      <aside class="buy-box" aria-label="Purchase details">
        <p class="detail-price">{{ price }}</p>
        <p class="detail-stock" :class="{ unavailable: !inStock }">{{ inStock ? 'In stock' : 'Out of stock' }}</p>
        <p v-if="inStock" class="stock-count">{{ product.units_in_stock }} available</p>
        <button class="buy-button" type="button" :disabled="!inStock" @click="checkout.showModal()">
          Buy now
        </button>
        <p class="checkout-note">Demo checkout. No payment required.</p>
      </aside>
    </div>

    <dialog ref="checkout" class="checkout-dialog" aria-labelledby="checkout-title">
      <form method="dialog">
        <h2 id="checkout-title">Order summary</h2>
        <dl class="checkout-summary">
          <div><dt>Product</dt><dd>{{ product.name }}</dd></div>
          <div><dt>Quantity</dt><dd>1</dd></div>
          <div><dt>Total</dt><dd>{{ price }}</dd></div>
        </dl>
        <p class="checkout-note">This demo does not place an order or collect payment.</p>
        <button class="secondary" type="submit">Continue browsing</button>
      </form>
    </dialog>
  </section>
</template>
