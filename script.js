// Catalog rendering and shared interactions.
const pageLang = (document.documentElement.lang || "en").toLowerCase();
const locale = pageLang.startsWith("zh") ? "zh" : pageLang.startsWith("es") ? "es" : "en";
const imagePrefix = document.documentElement.dataset.imagePrefix || "";

const UI = {
  en: {
    view: "View", factoryModel: "Factory model", specialSourcing: "Special sourcing", byRequest: "BY REQUEST", viewProduct: "View product →", quote: "Quote",
    noMatch: "No matches. Clear the filters or try a seal type such as cable.",
    series: {"H Series":"H Series","FP Series":"FP Series","P Series":"P Series","Other Models":"Other Models"}
  },
  zh: {
    view: "查看", factoryModel: "工厂型号", specialSourcing: "特殊采购", byRequest: "按需供应", viewProduct: "查看产品 →", quote: "询价",
    noMatch: "没有找到匹配的型号。请清除筛选，或试试“钢丝封”等封条类型。",
    series: {"H Series":"H 系列","FP Series":"FP 系列","P Series":"P 系列","Other Models":"其他型号"}
  },
  es: {
    view: "Ver", factoryModel: "Modelo de fábrica", specialSourcing: "Abastecimiento especial", byRequest: "BAJO SOLICITUD", viewProduct: "Ver producto →", quote: "Cotizar",
    noMatch: "Sin resultados. Borre los filtros o pruebe con otro tipo de sello.",
    series: {"H Series":"Serie H","FP Series":"Serie FP","P Series":"Serie P","Other Models":"Otros modelos"}
  }
}[locale];

const productGrid = document.getElementById("productGrid");
const productSelect = document.getElementById("productSelect");
const productSearch = document.getElementById("productSearch");
const visibleProductCount = document.getElementById("visibleProductCount");
const catalogEmpty = document.getElementById("catalogEmpty");
const filterButtons = [...document.querySelectorAll(".catalog-filter")];
let activeSeries = "all";
let searchTerm = "";

const moreModels = document.getElementById("showMoreModels");
const clearCatalog = document.getElementById("clearCatalog");
const batchSize = 8;
let limit = moreModels ? batchSize : products.length;
const names = {
  Bolt: ["Bolt seal", "高保封", "Sello de perno", "container shipping freight cargo 集装箱 铅封 集裝箱 螺栓封 貨櫃 contenedor botella"],
  Cable: ["Cable seal", "钢丝封", "Sello de cable", "truck trailer container 钢丝封条 钢缆封 鋼絲封 camion remolque"],
  Plastic: ["Plastic seal", "塑料封条", "Sello de plástico", "bag tote courier bolsa 塑料封 塑膠封 快递"],
  Padlock: ["Padlock seal", "挂锁封", "Sello de candado", "挂锁 掛鎖"],
  Metal: ["Metal seal", "金属封条", "Sello metálico", "金属封 鐵皮封"],
  Meter: ["Meter seal", "仪表封", "Sello de medidor", "utility electricity water gas 电表封 水表封 電表封 contador"],
  Security: ["Security seal", "安全封条", "Sello de seguridad", "其他"]
};
const languageIndex = { en: 0, zh: 1, es: 2 }[locale];
const family = p => names[p.category.split(" ")[0]] || names.Security;
const normalize = value => value.toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g, "").replace(/[^a-z0-9\u3400-\u9fff]/g, "");
const searchIndex = new Map(products.map(p => [p, [p.model,p.id,p.title,p.series,p.category,...family(p),"security seals tamper evident seals sellos de seguridad precintos 安全封条 封條"].map(normalize).join(" ")]));
function filteredProducts() {
  const tokens = searchTerm.split(/\s+/).map(normalize).filter(Boolean);
  return products.filter((product) => {
    const seriesMatch = activeSeries === "all" || product.series === activeSeries;
    const haystack = searchIndex.get(product);
    const searchMatch = tokens.every(t => haystack.includes(t) || (t.length > 3 && t.endsWith("s") && haystack.includes(t.slice(0,-1))));
    return seriesMatch && searchMatch;
  });
}
function renderProducts(append = false) {
  if (!productGrid) return;
  const list = filteredProducts();
  const start = append ? productGrid.childElementCount : 0;
  if (!append) productGrid.replaceChildren();
  const markup = list.slice(start, limit).map((product) => `
    <article class="product-card reveal visible">
      <a class="product-card-image-link" href="${product.detailPage}" aria-label="${UI.view} ${product.model}">
        <div class="product-art catalog-product">
          <img src="${imagePrefix}${product.image}" alt="${product.model} ${family(product)[languageIndex]}" loading="lazy" decoding="async">
          <span class="product-series-chip">${UI.series[product.series] || product.series}</span>
          ${product.sourceType === "special" ? `<span class="product-source-chip">${UI.byRequest}</span>` : ""}
        </div>
      </a>
      <div class="product-meta"><span class="tag">${product.sourceType === "special" ? UI.specialSourcing : UI.factoryModel}</span></div>
      <h3>${product.model} · ${family(product)[languageIndex]}</h3>
      <div class="product-card-actions">
        <a class="text-link product-detail-link" href="${product.detailPage}">${UI.viewProduct}</a>
        <a class="quote-mini-link" data-model="${product.id}" href="?product=${encodeURIComponent(product.id)}#contact">${UI.quote}</a>
      </div>
    </article>`).join("");
  productGrid.insertAdjacentHTML("beforeend", markup);
  if (moreModels) moreModels.hidden = list.length <= limit;
  if (clearCatalog) clearCatalog.hidden = !searchTerm && activeSeries === "all";
  if (visibleProductCount) visibleProductCount.textContent = list.length;
  if (catalogEmpty) { catalogEmpty.hidden = list.length !== 0; catalogEmpty.textContent = UI.noMatch; }
}
function populateProductSelect() {
  if (!productSelect) return;
  const otherOption = productSelect.querySelector('option[value="other"]');
  products.forEach((product) => {
    const option = document.createElement("option");
    option.value = product.id;
    option.textContent = product.model;
    productSelect.insertBefore(option, otherOption);
  });
  const requestedProduct = new URLSearchParams(window.location.search).get("product");
  if (requestedProduct && products.some((p) => p.id === requestedProduct)) productSelect.value = requestedProduct;
}
productSearch?.addEventListener("input", (event) => { searchTerm = event.target.value.trim().toLowerCase(); limit = moreModels ? batchSize : products.length; renderProducts(); });
filterButtons.forEach((button) => button.addEventListener("click", () => {
  activeSeries = button.dataset.series;
  limit = moreModels ? batchSize : products.length;
  filterButtons.forEach(b => {
    b.classList.toggle("active", b === button);
    b.setAttribute("aria-pressed", String(b === button));
  });
  renderProducts();
}));
filterButtons.forEach(b => b.setAttribute("aria-pressed", String(b.dataset.series === activeSeries)));
moreModels?.addEventListener("click", () => {
  const firstNew = productGrid.childElementCount;
  limit += batchSize;
  renderProducts(true);
  productGrid.children[firstNew]?.querySelector("a")?.focus({preventScroll:true});
});
clearCatalog?.addEventListener("click", () => {
  productSearch.value = searchTerm = "";
  filterButtons.find(b => b.dataset.series === "all")?.click();
  productSearch.focus();
});
productGrid?.addEventListener("click", event => {
  const link = event.target.closest("a[data-model]");
  if (!link || !productSelect || event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
  event.preventDefault();
  productSelect.value = link.dataset.model;
  productSelect.dispatchEvent(new Event("change", {bubbles:true}));
  const url = new URL(location.href);
  url.searchParams.set("product", link.dataset.model);
  url.hash = "contact";
  if (url.protocol === "file:") location.hash = "contact";
  else history.pushState(null, "", url);
  document.getElementById("contact")?.scrollIntoView();
  productSelect.focus({preventScroll:true});
});
window.addEventListener("popstate", () => {
  const id = new URLSearchParams(location.search).get("product");
  if (productSelect && products.some(p => p.id === id)) productSelect.value = id;
});
populateProductSelect(); renderProducts();

const menuButton = document.querySelector(".menu-button");
const mainNav = document.querySelector(".main-nav");
if (menuButton && mainNav) {
  menuButton.addEventListener("click", () => {
    const isOpen = mainNav.classList.toggle("open");
    menuButton.setAttribute("aria-expanded", isOpen);
  });
  document.querySelectorAll(".main-nav a").forEach((link) => link.addEventListener("click", () => {
    mainNav.classList.remove("open"); menuButton.setAttribute("aria-expanded", "false");
  }));
}
const year = document.getElementById("year"); if (year) year.textContent = new Date().getFullYear();
const revealItems = document.querySelectorAll(".reveal");
const observer = new IntersectionObserver((entries) => entries.forEach((entry) => {
  if (entry.isIntersecting) { entry.target.classList.add("visible"); observer.unobserve(entry.target); }
}), { threshold: 0.12 });
revealItems.forEach((item) => observer.observe(item));
