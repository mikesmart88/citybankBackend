from django.test import TestCase
from .utils import get_exchange_rates
from .mailservice import send_mail

# Create your tests here.

send_mail(
                    "uzomamicheal07@gmail.com",
                    f"""
<section
  style="
    width:100%;
    background-color:#f2f5f9;
    padding:25px 12px;
    box-sizing:border-box;
    font-family:'Work Sans',Arial,sans-serif;
  "
>
  <div
    style="
      width:100%;
      max-width:650px;
      margin:0 auto;
      background:#ffffff;
      overflow:hidden;
      border-radius:14px;
    "
  >

    <!-- Header -->
    <div
      style="
        padding:30px;
        background:linear-gradient(120deg,#07172c,#102d50,#075eaa);
        color:#ffffff;
        display:flex;
        align-items:center;
        gap:12px;
      "
    >
      <div
        style="
          width:42px;
          height:42px;
          display:flex;
          align-items:center;
          justify-content:center;
          border:1px solid rgba(255,255,255,0.25);
          border-radius:12px;
          font-size:25px;
          font-weight:800;
          color:#ffffff;
        "
      >
        C
      </div>

      <div>
        <h2
          style="
            margin:0;
            font-size:19px;
            font-weight:800;
            letter-spacing:2px;
            color:#ffffff;
          "
        >
          CITY BANK
        </h2>
        <small
          style="
            color:#a9c8ed;
            font-size:9px;
            letter-spacing:2px;
            font-weight:600;
          "
        >
          BANKING MADE SIMPLE
        </small>
      </div>
    </div>

    <!-- Email Content -->
    <div
      style="
        padding:30px 25px;
        color:#263449;
        line-height:1.6;
      "
    >

      <p
        style="
          margin:0 0 18px;
          font-size:14px;
          color:#64748b;
        "
      >
        Hello ,
      </p>

      <h2
        style="
          margin:0 0 12px;
          font-size:22px;
          line-height:1.4;
          color:#10233d;
          letter-spacing:-0.5px;
        "
      >
        email_head
      </h2>

      <p
        style="
          margin:0 0 22px;
          font-size:13px;
          line-height:1.8;
          color:#64748b;
        "
      >
        This is a notification regarding a transaction on your City Bank
        account. Please review the transaction details below.
      </p>

      <!-- Transaction Details -->
      <div
        style="
          margin:20px 0;
          padding:20px;
          border:1px solid #e8edf4;
          border-radius:12px;
          background:#f8fafc;
        "
      >
        <h3
          style="
            margin:0 0 15px;
            color:#10233d;
            font-size:14px;
            font-weight:700;
          "
        >
          Transaction details
        </h3>

        <table
          style="
            width:100%;
            border-collapse:collapse;
            border-spacing:0;
          "
        >
          <tr>
            <th style="padding:12px 5px;text-align:left;width:45%;border-bottom:1px solid #e8edf4;font-size:12px;font-weight:500;color:#64748b;">
              Transaction Type
            </th>
            <td style="padding:12px 5px;text-align:right;border-bottom:1px solid #e8edf4;font-size:12px;font-weight:600;color:#263449;">
              transaction.type
            </td>
          </tr>

          <tr>
            <th style="padding:12px 5px;text-align:left;border-bottom:1px solid #e8edf4;font-size:12px;font-weight:500;color:#64748b;">
              Amount
            </th>
            <td style="padding:12px 5px;text-align:right;border-bottom:1px solid #e8edf4;font-size:13px;font-weight:700;color:#10233d;">
              transaction.currencySigntransaction.amount:,.2f
            </td>
          </tr>

          <tr>
            <th style="padding:12px 5px;text-align:left;border-bottom:1px solid #e8edf4;font-size:12px;font-weight:500;color:#64748b;">
              Description
            </th>
            <td style="padding:12px 5px;text-align:right;border-bottom:1px solid #e8edf4;font-size:12px;color:#263449;">
              transaction.destination
            </td>
          </tr>

          <tr>
            <th style="padding:12px 5px;text-align:left;border-bottom:1px solid #e8edf4;font-size:12px;font-weight:500;color:#64748b;">
              Reference
            </th>
            <td style="padding:12px 5px;text-align:right;border-bottom:1px solid #e8edf4;font-size:12px;color:#263449;">
              #transaction.id
            </td>
          </tr>

          <tr>
            <th style="padding:12px 5px;text-align:left;border-bottom:1px solid #e8edf4;font-size:12px;font-weight:500;color:#64748b;">
              Date &amp; Time
            </th>
            <td style="padding:12px 5px;text-align:right;border-bottom:1px solid #e8edf4;font-size:12px;color:#263449;">
              transaction.created_at.strftime("%d-%m-%y %I:%M%p").lower()
            </td>
          </tr>

          <tr>
            <th style="padding:12px 5px;text-align:left;font-size:12px;font-weight:500;color:#64748b;">
              Status
            </th>
            <td style="padding:12px 5px;text-align:right;font-size:12px;font-weight:700;color:#0878e8;">
              transaction.status
            </td>
          </tr>
        </table>
      </div>

      <!-- Security Notice -->
      <div
        style="
          padding:16px;
          margin-top:25px;
          border-left:3px solid #0878e8;
          background:#f0f6ff;
          border-radius:5px;
        "
      >
        <strong style="font-size:12px;color:#10233d;">
          Security notice
        </strong>

        <p
          style="
            margin:7px 0 0;
            font-size:12px;
            line-height:1.8;
            color:#64748b;
          "
        >
          If you did not initiate or authorize this transaction,
          please contact our support team immediately.
        </p>
      </div>

      <p
        style="
          margin:25px 0 5px;
          font-size:12px;
          line-height:1.8;
          color:#64748b;
        "
      >
        Need assistance? Contact City Bank support at:
        <br>
        <a
          href="mailto:support@citymobilebank.com"
          style="color:#0878e8;text-decoration:none;font-weight:600;"
        >
          support@citymobilebank.com
        </a>
      </p>

      <p
        style="
          margin:20px 0 0;
          font-size:12px;
          color:#64748b;
        "
      >
        Thank you for banking with City Bank.
      </p>

      <p
        style="
          margin:5px 0 0;
          font-size:13px;
          font-weight:700;
          color:#10233d;
        "
      >
        City Bank Team
      </p>

    </div>

    <!-- Footer -->
    <div
      style="
        padding:22px 20px;
        background:#08182b;
        text-align:center;
      "
    >
      <p
        style="
          margin:0 0 8px;
          color:#ffffff;
          font-size:11px;
          font-weight:700;
          letter-spacing:2px;
        "
      >
        CITY BANK
      </p>

      <p
        style="
          margin:0;
          color:#91a3b9;
          font-size:10px;
          line-height:1.8;
        "
      >
        This is an automated transaction notification.
        Please do not reply directly to this email.
      </p>

      <p
        style="
          margin:12px 0 0;
          color:#71849b;
          font-size:10px;
        "
      >
        &copy; 2026 City Bank. All rights reserved.
      </p>
    </div>

  </div>
</section>
""",                    "Welcome to Leadbank",
                    f"Micheal",
                )
