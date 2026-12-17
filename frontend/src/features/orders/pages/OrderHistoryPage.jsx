import { useEffect, useState } from 'react'
import { Link } from 'react-router'

import { getMyOrders } from '../services/ordersService.js'
import { formatPrice } from '../../../shared/utils/formatPrice.js'
import './workflow.css'

const STATUS_LABELS = {
  QUEUED: 'ثبت‌شده در دمو',
  IN_PREPARATION: 'در حال آماده‌سازی (نمایشی)',
  READY: 'آماده تحویل (نمایشی)',
  COMPLETED: 'تکمیل‌شده (نمایشی)',
}

export default function OrderHistoryPage() {
  const [orders, setOrders] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  useEffect(() => {
    let active = true

    getMyOrders()
      .then((data) => { if (active) setOrders(data) })
      .catch((requestError) => { if (active) setError(requestError.message) })
      .finally(() => { if (active) setLoading(false) })

    return () => { active = false }
  }, [])

  return (
    <section className="workflow-page">
      <h1>سفارش‌های نمایشی من</h1>
      <p className="workflow-muted">سفارش‌ها فقط در حافظه مرورگر همین دستگاه ذخیره می‌شوند.</p>
      {loading && <p>در حال دریافت سفارش‌ها...</p>}
      {error && <p className="workflow-error" role="alert">{error}</p>}
      {!loading && !error && orders.length === 0 && (
        <p className="workflow-empty">هنوز سفارشی در این مرورگر ثبت نکرده‌ای.</p>
      )}
      <div className="workflow-list">
        {orders.map((order) => (
          <article className="workflow-item" key={order.id}>
            <div className="workflow-row">
              <strong>سفارش {String(order.id).slice(-8)}</strong>
              <span className="workflow-status">{STATUS_LABELS[order.status] || 'نمایشی'}</span>
            </div>
            <div className="workflow-row">
              <span>میز {order.table_number}</span>
              <strong>{formatPrice(order.total)}</strong>
            </div>
            <Link to={`/orders/${encodeURIComponent(order.id)}`} className="workflow-link">مشاهده جزئیات</Link>
          </article>
        ))}
      </div>
    </section>
  )
}
