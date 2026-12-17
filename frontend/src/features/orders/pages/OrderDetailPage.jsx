import { useEffect, useState } from 'react'
import { Link, useParams } from 'react-router'

import { formatPrice } from '../../../shared/utils/formatPrice.js'
import { getOrder } from '../services/ordersService.js'
import './workflow.css'

const STATUS_LABELS = {
  QUEUED: 'ثبت‌شده در دمو',
  IN_PREPARATION: 'در حال آماده‌سازی (نمایشی)',
  READY: 'آماده تحویل (نمایشی)',
  COMPLETED: 'تکمیل‌شده (نمایشی)',
}

export default function OrderDetailPage() {
  const { orderId } = useParams()
  const [order, setOrder] = useState(null)
  const [error, setError] = useState('')

  useEffect(() => {
    let active = true

    getOrder(orderId)
      .then((data) => {
        if (active) setOrder(data)
      })
      .catch((requestError) => {
        if (active) setError(requestError.message)
      })

    return () => { active = false }
  }, [orderId])

  if (error) {
    return (
      <section className="workflow-page">
        <p className="workflow-error" role="alert">{error}</p>
        <Link to="/orders">بازگشت به سفارش‌ها</Link>
      </section>
    )
  }
  if (!order) return <p>در حال دریافت سفارش نمایشی...</p>

  return (
    <section className="workflow-page">
      <div className="workflow-card">
        <p className="workflow-success">سفارش نمایشی با موفقیت ثبت شد.</p>
        <div className="workflow-row">
          <h1>جزئیات سفارش</h1>
          <span className="workflow-status">{STATUS_LABELS[order.status] || order.status}</span>
        </div>
        <div className="workflow-row"><span>شماره سفارش</span><strong dir="ltr">{order.id}</strong></div>
        <div className="workflow-row"><span>میز</span><strong>{order.table_number}</strong></div>
        <div className="workflow-row"><span>پرداخت</span><strong>در این Prototype انجام نمی‌شود</strong></div>
        <div className="workflow-row"><span>مبلغ کل</span><strong>{formatPrice(order.total)}</strong></div>
      </div>

      <h2>اقلام سفارش</h2>
      <div className="workflow-list">
        {order.items.map((item) => (
          <article className="workflow-item" key={item.id}>
            <div className="workflow-row">
              <strong>{item.food_name_snapshot} × {item.quantity}</strong>
              <span className="workflow-status">{STATUS_LABELS[item.status] || 'نمایشی'}</span>
            </div>
            <strong>{formatPrice(item.line_total + (item.addons || []).reduce((sum, addon) => sum + Number(addon.line_total), 0))}</strong>
            {item.addons?.length > 0 && (
              <ul>
                {item.addons.map((addon, index) => (
                  <li key={`${item.id}-${index}`}>{addon.addon_name_snapshot} × {addon.quantity}</li>
                ))}
              </ul>
            )}
          </article>
        ))}
      </div>

      {order.customer_note && <p>توضیحات: {order.customer_note}</p>}
      <Link to="/orders" className="workflow-link">سفارش‌های من</Link>
      <Link to="/" className="workflow-link">بازگشت به منو</Link>
    </section>
  )
}
