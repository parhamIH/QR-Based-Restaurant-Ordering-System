import {
  House,
  ReceiptText,
  Search,
  ShoppingBag,
  Utensils,
} from 'lucide-react'
import { Link, useLocation, Outlet } from 'react-router'

import { useCart } from '../../cart/context/useCart.js'

export default function CustomerLayout() {
  const { itemCount } = useCart()
  const { pathname, hash } = useLocation()
  const isDetailsPage = pathname.startsWith('/items/')
  const isHomeActive = pathname === '/' && !hash
  const isMenuActive = pathname === '/' && hash === '#menuSection'
  const isCartActive = pathname === '/cart'
  const isOrdersActive = pathname.startsWith('/orders')

  return (
    <div
      className={`customer-layout vegan-device ${
        isDetailsPage ? 'vegan-device--details' : ''
      }`}
    >
      <header className="customer-header vegan-topbar">
        <Link to="/" className="customer-brand vegan-brand">
          <img
            className="gaia-brand-image"
            src={`${import.meta.env.BASE_URL}images/gaia-mask.webp`}
            alt=""
            aria-hidden="true"
            width="48"
            height="40"
          />
          <span className="vegan-brand__copy">
            <strong>GAIA ROOTS</strong>
            <small>GOOD FOOD. DEEPER ROOTS.</small>
          </span>
        </Link>

        <div className="vegan-top-actions">
          <Link
            to="/about"
            className="customer-about-link"
            aria-label="Ø¯Ø±Ø¨Ø§Ø±Ù‡ Ù…Ø§"
          >
            Ø¯Ø±Ø¨Ø§Ø±Ù‡ Ù…Ø§
          </Link>
          <Link
            to="/#menu-search"
            className="vegan-icon-button"
            aria-label="Ø¬Ø³Øªâ€ŒÙˆØ¬Ùˆ Ø¯Ø± Ù…Ù†Ùˆ"
          >
            <Search size={19} />
          </Link>
          <Link
            to="/cart"
            className="vegan-icon-button vegan-icon-button--cart"
            aria-label={`Ø³Ø¨Ø¯ Ø®Ø±ÛŒØ¯ØŒ ${itemCount} Ù‚Ù„Ù…`}
          >
            <ShoppingBag size={19} />
            {itemCount > 0 && (
              <span className="vegan-cart-count">{itemCount}</span>
            )}
          </Link>
        </div>
      </header>
      <main
        className={`customer-main vegan-main ${
          isDetailsPage ? 'vegan-main--details' : ''
        }`}
      >
        <Outlet />
      </main>
      <nav
        className={`vegan-bottom-nav ${
          isDetailsPage ? 'vegan-bottom-nav--flow' : ''
        }`}
        aria-label="Ù†Ø§ÙˆØ¨Ø±ÛŒ Ø§ØµÙ„ÛŒ"
      >
        <Link
          to="/"
          className={`vegan-nav-item ${isHomeActive ? 'is-active' : ''}`}
          aria-current={isHomeActive ? 'page' : undefined}
        >
          <House size={20} />
          <span>Ø®Ø§Ù†Ù‡</span>
        </Link>
        <Link
          to="/#menuSection"
          className={`vegan-nav-item ${isMenuActive ? 'is-active' : ''}`}
          aria-current={isMenuActive ? 'page' : undefined}
        >
          <Utensils size={20} />
          <span>Ù…Ù†Ùˆ</span>
        </Link>
        <Link
          to="/cart"
          className={`vegan-nav-item ${isCartActive ? 'is-active' : ''}`}
          aria-current={isCartActive ? 'page' : undefined}
        >
          <ShoppingBag size={20} />
          <span>Ø³Ø¨Ø¯ Ø®Ø±ÛŒØ¯</span>
        </Link>
        <Link
          to="/orders"
          className={`vegan-nav-item ${isOrdersActive ? 'is-active' : ''}`}
          aria-current={isOrdersActive ? 'page' : undefined}
        >
          <ReceiptText size={20} />
          <span>Ø³ÙØ§Ø±Ø´â€ŒÙ‡Ø§</span>
        </Link>
      </nav>
    </div>
  )
}

