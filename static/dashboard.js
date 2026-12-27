const searchInput = document.getElementById("search");
const productList = document.getElementById("product-list");
const chartTitle = document.getElementById("chart-title");
const message = document.getElementById("message");
const canvas = document.getElementById("price-chart");

let chart = null;
let searchTimer = null;


async function loadProducts(search = "") {
  const params = new URLSearchParams({ limit: "50" });
  if (search) params.set("search", search);

  const response = await fetch(`/products?${params}`);
  const products = await response.json();

  productList.innerHTML = "";

  if (products.length === 0) {
    productList.innerHTML = "<li>No products found</li>";
    return;
  }

  for (const product of products) {
    const li = document.createElement("li");
    const price = product.latest_price !== null
      ? `£${product.latest_price.toFixed(2)}`
      : "-";

    const nameSpan = document.createElement("span");
    nameSpan.textContent = product.name;
    const priceSpan = document.createElement("span");
    priceSpan.textContent = price;

    li.append(nameSpan, priceSpan);
    li.addEventListener("click", () => selectProduct(product.id, li));
    productList.appendChild(li);
  }
}


async function selectProduct(productId, listItem) {
  for (const item of productList.children) {
    item.classList.remove("active");
  }
  listItem.classList.add("active");

  const response = await fetch(`/products/${productId}/prices`);
  if (!response.ok) {
    message.textContent = "Could not load price history.";
    return;
  }
  const data = await response.json();
  drawChart(data);
}


function drawChart(data) {
  chartTitle.textContent = data.name;
  message.textContent =
    `${data.history.length} price records, ${data.predictions.length} predicted days`;

  const formatDate = (iso) => new Date(iso).toLocaleDateString();
  const labels = [
    ...data.history.map((h) => formatDate(h.scraped_at)),
    ...data.predictions.map((p) => formatDate(p.date)),
  ];

  const datasets = [{
    label: "Price (£)",
    data: data.history.map((h) => h.price),
    borderColor: "#3366cc",
    tension: 0.2,
  }];

  if (data.predictions.length > 0) {
    // Pad with nulls so the forecast starts at the last real point
    const padding = Array(data.history.length - 1).fill(null);
    const lastPrice = data.history[data.history.length - 1].price;

    datasets.push({
      label: "Prediction (£)",
      data: [...padding, lastPrice, ...data.predictions.map((p) => p.price)],
      borderColor: "#e67e22",
      borderDash: [6, 6],
    });
  }

  if (chart) chart.destroy();

  chart = new Chart(canvas, {
    type: "line",
    data: { labels, datasets },
  });
}


searchInput.addEventListener("input", () => {
  clearTimeout(searchTimer);
  searchTimer = setTimeout(() => loadProducts(searchInput.value.trim()), 300);
});

loadProducts();