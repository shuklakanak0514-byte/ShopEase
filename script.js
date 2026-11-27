const productGrid=document.getElementById("productGrid");
const categoryFilter=document.getElementById("categoryFilter");
const cartPanel=document.getElementById("cartPanel");
const cartOverlay=document.getElementById("cartOverlay");
let products=[],cart=[];
const money=value=>"₹"+Number(value).toLocaleString("en-IN");

async function loadProducts(){
  try{const response=await fetch("/api/products");if(!response.ok)throw Error();
    products=await response.json();renderProducts();}
  catch{productGrid.innerHTML="<p>Products could not be loaded. Refresh the page.</p>";}
}
function renderProducts(){
  const category=categoryFilter.value;
  const shown=category==="All"?products:products.filter(p=>p.category===category);
  productGrid.innerHTML=shown.map(p=>`
    <article class="product-card"><img src="${p.image}" alt="${p.name}" loading="lazy"
      onerror="this.src='https://placehold.co/600x400/f2f2ed/536b50?text=ShopEase'">
      <div class="product-info"><span class="product-category">${p.category}</span><h3>${p.name}</h3>
      <p>${p.description}</p><div class="product-bottom"><span class="price">${money(p.price)}</span>
      <button class="add-button" data-id="${p.id}">Add to cart +</button></div></div></article>`).join("");
}
function addToCart(id){const found=cart.find(x=>x.id===id);if(found)found.quantity++;else cart.push({id,quantity:1});renderCart();}
function removeFromCart(id){cart=cart.filter(x=>x.id!==id);renderCart();}
function renderCart(){
  document.getElementById("cartCount").textContent=cart.reduce((s,x)=>s+x.quantity,0);
  const total=cart.reduce((s,x)=>s+products.find(p=>p.id===x.id).price*x.quantity,0);
  document.getElementById("cartTotal").textContent=money(total);
  document.getElementById("cartItems").innerHTML=cart.length?cart.map(x=>{
    const p=products.find(y=>y.id===x.id);
    return `<div class="cart-line"><div><strong>${p.name}</strong><small>${money(p.price)} × ${x.quantity}</small></div>
      <div><strong>${money(p.price*x.quantity)}</strong><br><button class="remove-button" data-remove="${x.id}">Remove</button></div></div>`;
  }).join():'<p class="empty-cart">Your cart is empty.</p>';
}
function openCart(){cartPanel.classList.add("open");cartOverlay.classList.add("open");}
function closeCart(){cartPanel.classList.remove("open");cartOverlay.classList.remove("open");}

productGrid.addEventListener("click",e=>{const b=e.target.closest("[data-id]");if(b)addToCart(Number(b.dataset.id));});
document.getElementById("cartItems").addEventListener("click",e=>{const b=e.target.closest("[data-remove]");if(b)removeFromCart(Number(b.dataset.remove));});
categoryFilter.addEventListener("change",renderProducts);
document.getElementById("cartButton").addEventListener("click",openCart);
document.getElementById("closeCart").addEventListener("click",closeCart);
cartOverlay.addEventListener("click",closeCart);

document.getElementById("checkoutForm").addEventListener("submit",async e=>{
  e.preventDefault();const message=document.getElementById("checkoutMessage");
  if(!cart.length){message.textContent="Add a product before placing an order.";return;}
  const payload={name:document.getElementById("customerName").value.trim(),
    email:document.getElementById("customerEmail").value.trim(),items:cart};
  try{
    const response=await fetch("/api/orders",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(payload)});
    const result=await response.json();if(!response.ok)throw Error(result.error||"Order failed.");
    message.textContent=`Order #${result.order_id} placed! Total: ${money(result.total)}.`;
    cart=[];renderCart();e.target.reset();
  }catch(error){message.textContent=error.message;}
});
loadProducts();
