
import { useEffect, useState } from "react";
import "./App.css";

const API = import.meta.env.VITE_STORE_API_URL;

function App() {
  const [products, setProducts] = useState([]);
  const [cart, setCart] = useState(() => {
    try {
      return JSON.parse(localStorage.getItem("bestbuy-cart")) || [];
    } catch {
      return [];
    }
  });

  const [customer, setCustomer] = useState("");
  const [message, setMessage] = useState("");
  const [showCart, setShowCart] = useState(false);

  useEffect(() => {
    fetch(`${API}/products`)
      .then(response => response.json())
      .then(setProducts)
      .catch(() => setMessage("Could not load products"));
  }, []);

  useEffect(() => {
    localStorage.setItem("bestbuy-cart", JSON.stringify(cart));
  }, [cart]);

  function addToCart(product) {
    setCart(current => {
      const existing = current.find(item => item.id === product.id);

      if (existing) {
        return current.map(item =>
          item.id === product.id
            ? { ...item, quantity: item.quantity + 1 }
            : item
        );
      }

      return [...current, { ...product, quantity: 1 }];
    });

    setMessage(`${product.name} added to cart`);
  }

  function updateQuantity(id, quantity) {
    if (quantity < 1) return;

    setCart(current =>
      current.map(item =>
        item.id === id ? { ...item, quantity } : item
      )
    );
  }

  function removeItem(id) {
    setCart(current => current.filter(item => item.id !== id));
  }

  const totalItems = cart.reduce(
    (sum, item) => sum + item.quantity,
    0
  );

  const total = cart.reduce(
    (sum, item) => sum + item.price * item.quantity,
    0
  );

  async function checkout(event) {
    event.preventDefault();
    setMessage("");

    try {
      const response = await fetch(`${API}/orders`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json"
        },
        body: JSON.stringify({
          customer_name: customer,
          items: cart.map(item => ({
            product_id: item.id,
            quantity: item.quantity
          }))
        })
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || "Checkout failed");
      }

      setMessage(
        `Order #${data.order_id} placed successfully! Total: $${data.total.toFixed(2)}`
      );

      setCart([]);
      setCustomer("");
      setShowCart(false);

    } catch (error) {
      setMessage(error.message);
    }
  }

  return (
    <div className="app">

      <header>
        <h1>BEST BUY</h1>
        <p>Technology made simple.</p>

        <button onClick={() => setShowCart(false)}>
          Continue Shopping
        </button>

        <button onClick={() => setShowCart(true)}>
          Cart ({totalItems})
        </button>
      </header>

      <main>

        {message && <div className="message">{message}</div>}

        {!showCart ? (
          <>
            <section className="hero">
              <h2>Discover Your Next Favorite Tech</h2>
              <p>Explore our latest electronics and accessories.</p>
            </section>

            <h2>Our Products</h2>

            <div className="products">
              {products.map(product => (
                <div className="card" key={product.id}>
                  <h3>{product.name}</h3>

                  <p className="price">
                    ${product.price.toFixed(2)}
                  </p>

                  <button onClick={() => addToCart(product)}>
                    Add to Cart
                  </button>
                </div>
              ))}
            </div>
          </>
        ) : (
          <section>
            <h2>Your Shopping Cart</h2>

            {cart.length === 0 ? (
              <p>Your cart is empty.</p>
            ) : (
              <>
                {cart.map(item => (
                  <div className="cart-item" key={item.id}>
                    <div>
                      <h3>{item.name}</h3>
                      <p>${item.price.toFixed(2)} each</p>
                    </div>

                    <div className="quantity">
                      <button
                        onClick={() =>
                          updateQuantity(item.id, item.quantity - 1)
                        }
                        disabled={item.quantity <= 1}
                      >
                        -
                      </button>

                      <span>{item.quantity}</span>

                      <button
                        onClick={() =>
                          updateQuantity(item.id, item.quantity + 1)
                        }
                      >
                        +
                      </button>
                    </div>

                    <p>
                      ${(item.price * item.quantity).toFixed(2)}
                    </p>

                    <button onClick={() => removeItem(item.id)}>
                      Remove
                    </button>
                  </div>
                ))}

                <div className="checkout">
                  <h3>Order Summary</h3>

                  <p>Items: {totalItems}</p>

                  <h2>${total.toFixed(2)}</h2>

                  <form onSubmit={checkout}>
                    <label>Customer Name</label>

                    <input
                      value={customer}
                      onChange={e => setCustomer(e.target.value)}
                      placeholder="Enter your name"
                      required
                    />

                    <button type="submit">
                      Place Order
                    </button>
                  </form>
                </div>
              </>
            )}
          </section>
        )}

      </main>

      <footer>
        Best Buy Cloud-Native Store
      </footer>

    </div>
  );
}

export default App;
