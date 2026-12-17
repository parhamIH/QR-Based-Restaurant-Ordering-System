import { useState } from 'react'
import { Link, useNavigate } from 'react-router'

import { useCart } from '../../cart/context/useCart.js'
import { formatPrice } from '../../../shared/utils/formatPrice.js'
import { getTableSessionToken } from '../../customer/services/tableService.js'
import { createDemoOrder } from '../../orders/services/ordersService.js'
import '../../orders/pages/workflow.css'

export default function CheckoutPage() {
  const navigate = useNavigate()
  const { items, clearCart } = useCart()
  const [customerNote, setCustomerNote] = useState('')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  const estimatedTotal = items.reduce((total, item) => {
    const addonTotal = (item.addons || []).reduce(
      (sum, addon) => sum + Number(addon.unitPrice) * Number(addon.quantity),
      0,
    )
    return total + (Number(item.unitPrice) + addonTotal) * Number(item.quantity)
  }, 0)

  async function handleSubmit() {
    if (loading) return
    if (!items.length) {
      setError('سبد خرید خالی است.')
      return
    }
    if (!getTableSessionToken()) {
      navigate('/table')
      return
    }

    setError('')
    setLoading(true)

    try {
      const order = await createDemoOrder(items, customerNote)
      clearCart()
      navigate(`/orders/${encodeURIComponent(order.id)}`)
    } catch (requestError) {
      setError(requestError.message)
    } finally {
      setLoading(false)
    }
  }

  return (
    <section className="workflow-page">
      <h1>تکمیل سفارش نمایشی</h1>
      <p className="workflow-muted">
        این نسخه Prototype است؛ سفارش فقط در همین مرورگر ذخیره می‌شود و هیچ پرداخت واقعی انجام نمی‌شود.
      </p>

      <div className="workflow-card">
        {items.map((item) => {
          const addonTotal = (item.addons || []).reduce(
            (sum, addon) => sum + Number(addon.unitPrice) * Number(addon.quantity),
            0,
          )
          return (
            <div className="workflow-row" key={item.lineId}>
              <span>{item.name} × {item.quantity}</span>
              <strong>{formatPrice((Number(item.unitPrice) + addonTotal) * Number(item.quantity))}</strong>
            </div>
          )
        })}
        <div className="workflow-total">
          <span>جمع نمایشی</span>
          <strong>{formatPrice(estimatedTotal)}</strong>
        </div>
      </div>

      <label className="workflow-field">
        توضیحات سفارش (اختیاری)
        <textarea
          rows="3"
          maxLength={500}
          value={customerNote}
          onChange={(event) => setCustomerNote(event.target.value)}
          placeholder="مثلاً بدون سس یا کم‌نمک"
        />
      </label>

      {error && <p className="workflow-error" role="alert">{error}</p>}

      <button
        type="button"
        className="workflow-button workflow-button--primary"
        disabled={loading || items.length === 0}
        onClick={handleSubmit}
      >
        {loading ? 'در حال ثبت سفارش نمایشی...' : 'ثبت سفارش نمایشی'}
      </button>
      <Link to="/cart" className="workflow-link">بازگشت به سبد خرید</Link>
    </section>
  )
}
