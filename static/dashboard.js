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
  message.textContent = `${data.history.length} price records`;

  const labels = data.history.map(
    (h) => new Date(h.scraped_at).toLocaleString()
  );
  const prices = data.history.map((h) => h.price);

  if (chart) chart.destroy();

  chart = new Chart(canvas, {
    type: "line",
    data: {
      labels: labels,
      datasets: [{
        label: "Price (£)",
        data: prices,
        borderColor: "#3366cc",
        tension: 0.2,
      }],
    },
  });
}


searchInput.addEventListener("input", () => {
  clearTimeout(searchTimer);
  searchTimer = setTimeout(() => loadProducts(searchInput.value.trim()), 300);
});

loadProducts();