import { createBrowserRouter } from 'react-router'

import RootLayout from '../layouts/RootLayout.jsx'
import NotFoundPage from '../pages/NotFoundPage.jsx'

import CustomerLayout from '../../features/customer/layouts/CustomerLayout.jsx'
import MenuItemDetailsPage from '../../features/catalog/pages/MenuItemDetailsPage.jsx'
import MenuPage from '../../features/catalog/pages/MenuPage.jsx'
import AboutUsPage from '../../features/restaurant/pages/AboutUsPage.jsx'
import QrEntryPage from '../../features/customer/pages/QrEntryPage.jsx'
import TableIdentificationPage from '../../features/customer/pages/TableIdentificationPage.jsx'
import CartPage from '../../features/cart/pages/CartPage.jsx'
import CheckoutPage from '../../features/checkout/pages/CheckoutPage.jsx'
import OrderHistoryPage from '../../features/orders/pages/OrderHistoryPage.jsx'
import OrderDetailPage from '../../features/orders/pages/OrderDetailPage.jsx'

export const router = createBrowserRouter([
  {
    path: '/',
    Component: RootLayout,
    children: [
      { path: 'q/:qrToken', Component: QrEntryPage },
      {
        Component: CustomerLayout,
        children: [
          { index: true, Component: MenuPage },
          { path: 'about', Component: AboutUsPage },
          { path: 'items/:itemId', Component: MenuItemDetailsPage },
          { path: 'cart', Component: CartPage },
          { path: 'checkout', Component: CheckoutPage },
          { path: 'table', Component: TableIdentificationPage },
          { path: 'orders', Component: OrderHistoryPage },
          { path: 'orders/:orderId', Component: OrderDetailPage },
        ],
      },
      { path: '*', Component: NotFoundPage },
    ],
  },
])
