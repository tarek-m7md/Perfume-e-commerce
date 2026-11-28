let cart = [];

try {
  const cartString = localStorage.getItem("cart");
  if (cartString) cart = JSON.parse(cartString);
} catch (e) {
  cart = [];
}

function addToCart(id, name, price, image, btn) {
  let found = false;

  for (let i = 0; i < cart.length; i++) {
    if (cart[i].id == id) {
      cart[i].quantity = (cart[i].quantity || 1) + 1;
      found = true;
      break;
    }
  }

  if (!found) {
    cart.push({
      id: id,
      name: name,
      price: parseFloat(price),
      quantity: 1,
      image: image,
    });
  }

  localStorage.setItem("cart", JSON.stringify(cart));
  updateBadge();

  const original = btn.innerHTML;
  btn.innerHTML = "Added";
  btn.style.background = "var(--accent)";

  setTimeout(() => {
    btn.innerHTML = original;
    btn.style.background = "";
  }, 1500);
}

function removeFromCart(index) {
  cart.splice(index, 1);
  localStorage.setItem("cart", JSON.stringify(cart));
  updateBadge();
  location.reload();
}

function updateQuantity(index, change) {
  if (cart[index]) {
    cart[index].quantity += change;

    if (cart[index].quantity <= 0) {
      cart.splice(index, 1);
    }

    localStorage.setItem("cart", JSON.stringify(cart));
    updateBadge();
    location.reload();
  }
}

function updateBadge() {
  const badge = document.getElementById("cartBadge");

  if (badge) {
    let total = 0;

    for (let i = 0; i < cart.length; i++) {
      total += cart[i].quantity || 1;
    }

    badge.textContent = total;
  }
}

function displayCart() {
  const container = document.getElementById("cartContainer");

  if (!container) return;

  if (cart.length === 0) {
    container.innerHTML =
      '<p style="text-align:center; color:var(--accent); font-size:1.2rem;">Your cart is empty</p>';

    const totalSection = document.getElementById("cartTotalSection");
    if (totalSection) totalSection.style.display = "none";

    return;
  }

  let html = "";
  let total = 0;

  for (let i = 0; i < cart.length; i++) {
    const item = cart[i];
    const itemTotal = item.price * (item.quantity || 1);

    total += itemTotal;

    html += `
            <div class="cart-item">
                <div class="product-image">
                    <img src="/static/assets/${item.image}" alt="${item.name}">
                </div>

                <div class="cart-item-details">
                    <h3>${item.name}</h3>
                    <div class="product-price">$${item.price.toFixed(2)}</div>
                    <span class="quantity">Qty: ${item.quantity || 1}</span>
                </div>

                <div class="cart-actions">
                    <button class="btn btn-small" onclick="updateQuantity(${i}, -1)">−</button>
                    <span>${item.quantity || 1}</span>
                    <button class="btn btn-small" onclick="updateQuantity(${i}, 1)">+</button>
                    <br><br>
                    <button class="btn btn-remove" onclick="removeFromCart(${i})">Remove</button>
                </div>
            </div>
        `;
  }

  container.innerHTML = html;

  const totalEl = document.getElementById("cartTotal");
  const totalSection = document.getElementById("cartTotalSection");

  if (totalEl) {
    totalEl.textContent = total.toFixed(2);
  }

  if (totalSection) {
    totalSection.style.display = "block";
  }
}

document.addEventListener("DOMContentLoaded", function () {
  updateBadge();

  // Handle all add-to-cart buttons
  const addButtons = document.querySelectorAll(".add-cart-btn");

  addButtons.forEach((btn) => {
    btn.addEventListener("click", function () {
      const id = parseInt(this.dataset.productId);
      const name = this.dataset.productName;
      const price = parseFloat(this.dataset.productPrice);
      const image = this.dataset.productImage;

      addToCart(id, name, price, image, this);
    });
  });

  if (document.getElementById("cartContainer")) {
    displayCart();
  }

  // Handle product details buttons
  const detailsButton = document.querySelectorAll(".view-details");

  detailsButton.forEach((btn) => {
    btn.addEventListener("click", function () {
      const id = this.dataset.productId;
      window.location.href = `/product/${id}`;
    });
  });
});

// CATEGORY FILTERS

const categoriesbtns = document.querySelectorAll(".category-btn");

categoriesbtns.forEach((btn) => {
  btn.addEventListener("click", () => {
    const category = btn.dataset.category;
    const params = new URLSearchParams(window.location.search);

    if (category) {
      params.set("category", category);
    } else {
      params.delete("category");
    }

    window.location.href = `/product?${params.toString()}`;
  });
});

// SEARCH

const searchToggle = document.getElementById("searchToggle");
const searchWrapper = document.querySelector(".search-wrapper");
const searchClose = document.getElementById("searchClose");
const searchInput = document.getElementById("searchInput");

if (searchToggle && searchWrapper && searchInput) {
  searchToggle.addEventListener("click", () => {
    searchWrapper.classList.add("search-open");
    searchInput.focus();
  });

  searchClose?.addEventListener("click", () => {
    searchWrapper.classList.remove("search-open");
    searchInput.value = "";
  });
}

/* =========================
   HOME HERO SLIDER
========================= */

const slides = document.querySelectorAll(".slide");
const prevButton = document.querySelector(".slider-prev");
const nextButton = document.querySelector(".slider-next");
const currentCounter = document.querySelector(".slider-current");
const progressFill = document.querySelector(".slider-line-fill");

let currentSlide = 0;
let autoSlide;

function showSlide(index) {
  if (!slides.length) return;

  slides[currentSlide].classList.remove("active");

  currentSlide = (index + slides.length) % slides.length;

  slides[currentSlide].classList.add("active");

  updateSliderUI();
}

function updateSliderUI() {
  if (currentCounter) {
    currentCounter.textContent = String(currentSlide + 1).padStart(2, "0");
  }

  if (progressFill) {
    const progress = ((currentSlide + 1) / slides.length) * 100;
    progressFill.style.width = `${progress}%`;
  }
}

function nextSlide() {
  showSlide(currentSlide + 1);
}

function previousSlide() {
  showSlide(currentSlide - 1);
}

/* BUTTONS */

nextButton?.addEventListener("click", () => {
  nextSlide();
  restartAutoSlide();
});

prevButton?.addEventListener("click", () => {
  previousSlide();
  restartAutoSlide();
});

/* AUTOMATIC SLIDE */

function startAutoSlide() {
  autoSlide = setInterval(() => {
    nextSlide();
  }, 4000);
}

function restartAutoSlide() {
  clearInterval(autoSlide);
  startAutoSlide();
}

/* INITIALIZE */

if (slides.length) {
  updateSliderUI();
  startAutoSlide();
}
