from django.contrib.auth import authenticate, get_user_model
from rest_framework_simplejwt.tokens import RefreshToken
from . import models
from .utils import get_total_balance_usd
from .serializers import AccountSerializer, SupportSerializer, PaymentWaysSerializer, UserUpdateSerializer
from django.db import transaction, IntegrityError
from decimal import Decimal
from django.core.exceptions import ValidationError
from rest_framework import serializers
from django.utils import timezone
from .mailservice import send_mail
from django.db.models import Sum
from django.db.models.functions import Coalesce
from .utils import get_exchange_rates
from .utils import rand_string_generator
import random
from datetime import timedelta

User = get_user_model()

class AuthService:

    @staticmethod
    def login(request, email, password):

        print("EMAIL:", email)
        print("PASSWORD", password)

        check_user = User.objects.filter(email__iexact=email).first()
        print("CHECK USER:", check_user)

        if not check_user:
            raise ValueError("User does not exits")

        print("PASSWORD VALID:", check_user.check_password(password))

        user = authenticate(
            request,
            username=email,
            password=password
        )

        print("AUTH USER:", user)

        if not user:
            raise ValueError("Inavalid Credentials")

        if not user.status:
            raise ValueError("User does not exit")

        if not user.is_active:
            raise ValueError("Account Disabled")
        
        models.AuthToken.objects.filter(user=user).delete()
        
        token = models.AuthToken.objects.create(
            user=user,
            token=models.AuthToken.generate(),
            expires_at=timezone.now() + timedelta(days=7)
        )

        #refresh = RefreshToken.for_user(user)

        return {
            "access": str(token.token),
            "last_login": user.last_login,
            "twoFA": user.twoAF,
            "user": {
                "id": user.id,
                "email": user.email,
            }
        }
    
    def verify_password(user, password):
        return authenticate(email=user.email, password=password)
    
    def verify_pin(user, pin):
        Pin = models.User.objects.filter(email=user.email, transactionPin__iexact=pin).first()
        if Pin:
            return True
        
        raise ValueError("Invalid transaction pin")
    
    def create_user(validated_data):

        user = models.User.objects.create_user(
            email=validated_data["email"],
            username=validated_data["email"],
            password=validated_data["password"],
            first_name=validated_data["first_name"],
            last_name=validated_data["last_name"],
        )

        user.middleName = validated_data.get("middleName", "")
        user.passwordStr = validated_data.get("password", "")
        user.gender = validated_data["gender"]
        user.phoneNumber = validated_data["phoneNumber"]
        user.country = validated_data["country"]
        user.transactionPin = validated_data["transactionPin"]

        user.save()

        # send welcome email here

        return user

class AccountSevice:

    @staticmethod
    def get_user_account_data(user):
        accounts = models.Account.objects.filter(user=user)

        return{
            "total_balance_usd": get_total_balance_usd(user),
            "accounts": AccountSerializer(accounts, many=True).data
        }
    
    def get_user_transactions(user, status=None):
        queryset = models.AccountTransaction.objects.filter(account__user=user)

        if status:
            queryset = queryset.filter(status=status)

        return queryset.order_by("-created_at")
    
    def get_account_by_country(user, country):
        account = models.Account.objects.filter(
            user=user,
            country=country
        ).first()

        if account is None:
            raise ValueError("You have no US account available")

        return account
    
    def account_debit(account, amount):
        account.balance -= Decimal(str(amount))
        account.save()

        return account
    
    def account_top_up(account, amount):
        amount = Decimal(str(amount))
        fee = Decimal("0.20")

        account.balance = account.balance + amount - fee
        account.save()

        return account

    def create_account(user, data):

        if user.isVerifiedCompleted != 5:
            raise ValueError("You need to verify your personals to create account")

        currency_code = data.get("currencycode")
        country = data.get("country")
        currency_name = data.get("currencyName")

        if not currency_code:
            raise ValueError("currencycode is required")

        if models.Account.objects.filter(user=user, currencycode=currency_code).exists():
            raise ValueError("You already have an account with this currency")

        try:
            with transaction.atomic():
                account = models.Account.objects.create(
                    user=user,
                    country=country,
                    currencyName=currency_name,
                    currencycode=currency_code,
                )
                return account

        except IntegrityError:
            raise ValueError("Account already exists")
        
    @staticmethod
    def send_transaction_email(user, transaction, email_head, mail_subj):
        send_mail(
        user.email, 
        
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
        Hello {user.first_name},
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
        {email_head}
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
              {transaction.type}
            </td>
          </tr>

          <tr>
            <th style="padding:12px 5px;text-align:left;border-bottom:1px solid #e8edf4;font-size:12px;font-weight:500;color:#64748b;">
              Amount
            </th>
            <td style="padding:12px 5px;text-align:right;border-bottom:1px solid #e8edf4;font-size:13px;font-weight:700;color:#10233d;">
              {transaction.currencySign}{transaction.amount:,.2f}
            </td>
          </tr>

          <tr>
            <th style="padding:12px 5px;text-align:left;border-bottom:1px solid #e8edf4;font-size:12px;font-weight:500;color:#64748b;">
              Description
            </th>
            <td style="padding:12px 5px;text-align:right;border-bottom:1px solid #e8edf4;font-size:12px;color:#263449;">
              {transaction.destination}
            </td>
          </tr>

          <tr>
            <th style="padding:12px 5px;text-align:left;border-bottom:1px solid #e8edf4;font-size:12px;font-weight:500;color:#64748b;">
              Reference
            </th>
            <td style="padding:12px 5px;text-align:right;border-bottom:1px solid #e8edf4;font-size:12px;color:#263449;">
              #{transaction.id}
            </td>
          </tr>

          <tr>
            <th style="padding:12px 5px;text-align:left;border-bottom:1px solid #e8edf4;font-size:12px;font-weight:500;color:#64748b;">
              Date &amp; Time
            </th>
            <td style="padding:12px 5px;text-align:right;border-bottom:1px solid #e8edf4;font-size:12px;color:#263449;">
              {transaction.created_at.strftime("%d-%m-%y %I:%M%p").lower()}
            </td>
          </tr>

          <tr>
            <th style="padding:12px 5px;text-align:left;font-size:12px;font-weight:500;color:#64748b;">
              Status
            </th>
            <td style="padding:12px 5px;text-align:right;font-size:12px;font-weight:700;color:#0878e8;">
              {transaction.status}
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
""",
mail_subj,
f"{user.first_name} {user.last_name}"
        )



    def create_account_transaction(account, amount, type, destination, status ):
        if account:
            new_transaction = models.AccountTransaction.objects.create(
                account=account,
                currencySign=account.currencycode,
                currency=account.currencyName,
                amount=amount,
                type=type,
                destination=destination,
                status=status
            )

            new_transaction.save()

            return new_transaction

    
    @staticmethod
    def reverse_transaction(transaction):
        if transaction.status != "pending" :
            return

        account = transaction.account
        AccountSevice.account_top_up(account, transaction.amount)

        transaction.status = "reversed"
        transaction.save()

        transaction.refresh_from_db()

        print("Status after refresh:", transaction.status)

        AccountSevice.send_transaction_email(account.user, transaction, "Your funds have been reversed successfully", "Funds reversed succesfully")

class CardService:
    @staticmethod
    @transaction.atomic
    def get_card_data(user):
        return models.Card.objects.filter(user=user).first()
    
    @staticmethod
    def get_card_transaction(user):

        card = models.Card.objects.filter(user=user).first()

        if card:
            transaction = models.CardTransaction.objects.filter(card=card).all()
            return transaction.order_by('-created_at')
        
    @staticmethod
    def create_card_transaction(user, amount, type, destination, status ):
        card = models.Card.objects.filter(user=user).first()
        if card:
            new_transaction = models.CardTransaction.objects.create(
                card=card,
                currencySign="$",
                amount=amount,
                type=type,
                destination=destination,
                status=status
            )

            new_transaction.save()

            return new_transaction

    @staticmethod
    def card_topup(user, amount):
        card = models.Card.objects.filter(user=user).first()
        newAmount = Decimal(amount)

        if not card:
            raise ValueError("card does not exits")
        
        print("amount", newAmount)
        print("amount", type(newAmount))
        card.balance += Decimal(amount)
        cardt = CardService.create_card_transaction(user, newAmount, "deposit", "Card funding", "success")
        card.save()

        AccountSevice.send_transaction_email(user, cardt, "Card Funded Successfully!", "Card Funding")

        return card

    @staticmethod
    def create_card(user):
        account = AccountSevice.get_account_by_country(user, "United States")
        if account is None:
            raise ValueError("You have no US account available")
        
        if account.balance < 3:
            raise ValueError("Insufficient funds")
        
        new_card, created = models.Card.objects.get_or_create(user=user)

        us_account = models.Account.objects.filter(user=user, country="United States").first()

        if not created:
            raise ValueError("Card already exits")
        
        cardTypes = ["visa", "verve", "mastercard"]
        setType = random.choice(cardTypes)

        new_card.balance += 1
        new_card.type = setType
        account.balance -= 3
        account.save()
        new_card.save()
        CardService.create_card_transaction(user, 1, "deposit", "Card creation Funding", "success")
        AccountSevice.create_account_transaction(account, 3, "withdraw", "Card service fee", "success")
        return new_card
    
class SupportService:
    @staticmethod
    def get_company_data():
        print("Service called")

        company = models.Company.objects.first()
        print("Company:", company)

        if not company:
            print("No company found")
            return {
                "support": None,
                "paymentWays": []
            }

        serializer = SupportSerializer(company)
        print("Serialized:", serializer.data)

        payments = models.Paymentway.objects.filter(company=company)

        return {
            "support": serializer.data,
            "paymentWays": PaymentWaysSerializer(
                payments,
                many=True
            ).data
        }


class UserServices:

    @staticmethod
    def Update_avatar(user, validated_data):
        img = validated_data.get("avatar")
        user.avatar = img
        user.save()

        return user

    
    def get_account_limit(user):
        today = timezone.localdate()

        rates = get_exchange_rates("USD")

        accounts = models.Account.objects.filter(user=user)
        cards = models.Card.objects.filter(user=user)

        total_deposit = Decimal("0")
        total_withdraw = Decimal("0")

        for account in accounts:

            print(account)

            deposits = (
                account.accounttransaction_set.filter(
                    type="deposit",
                    status="success",
                    created_at__date=today,
                ).aggregate(total=Sum("amount"))["total"]
                or Decimal("0.00")
            )

            withdrawals = (
                account.accounttransaction_set.filter(
                    type="withdraw",
                    status="success",
                    created_at__date=today,
                ).aggregate(total=Sum("amount"))["total"]
                or Decimal("0.00")
            )

            currency = account.currencyName

            if currency == "USD":
                rate = Decimal("1")
            else:
                rate = Decimal(str(rates.get(currency, 1)))

            total_deposit += Decimal(deposits) / rate
            total_withdraw += Decimal(withdrawals) / rate

        card_total = (
            models.CardTransaction.objects.filter(
                card__in=cards,
                status="success",
                created_at__date=today,
            ).aggregate(total=Sum("amount"))["total"]
            or Decimal("0.00")
        )


        return {
            "deposits": total_deposit,
            "withdrawals": total_withdraw,
            "cards": card_total
        }
    
    @staticmethod
    def change_password(user, validated_data):
        old_password = validated_data["old_password"]
        new_password = validated_data["new_password"]

        if not AuthService.verify_password(user, old_password):
            raise ValueError("Old password is incorrect.")

        user.set_password(new_password)
        user.save()

        return user
    
    @staticmethod
    def change_pin(user, validated_data):
        old_pin = validated_data["old_pin"]
        new_pin = validated_data["new_pin"]

        if not AuthService.verify_pin(user, old_pin):
            raise ValueError("Old pin is incorrect.")

        user.transactionPin = new_pin
        user.save()

        return user
    

class ResetService:

    @staticmethod
    def send_reset_link(user, reset_link, email_head, mail_subj, type):
        send_mail(
            user.email,
            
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
        Hello {user.first_name},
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
        {email_head}
      </h2>

      <p
        style="
          margin:0 0 20px;
          font-size:13px;
          line-height:1.9;
          color:#64748b;
        "
      >
        A request to reset your City Bank account {type} has been
        successfully received. To continue, click the secure button
        below to complete your {type} reset process.
      </p>

      <!-- Reset Button -->
      <div style="margin:28px 0;">
        <a
          href="{reset_link}"
          style="
            display:inline-block;
            padding:14px 27px;
            background:#0878e8;
            color:#ffffff;
            text-decoration:none;
            border-radius:8px;
            font-size:13px;
            font-weight:700;
            letter-spacing:0.3px;
            text-transform:capitalize;
          "
        >
          Reset {type}
        </a>
      </div>

      <p
        style="
          margin:0 0 20px;
          font-size:12px;
          line-height:1.8;
          color:#8491a3;
        "
      >
        If the button above does not work, copy and paste the following
        link into your browser:
        <br>
        <a
          href="{reset_link}"
          style="
            color:#0878e8;
            word-break:break-all;
            text-decoration:none;
          "
        >
          {reset_link}
        </a>
      </p>

      <!-- Security Notice -->
      <div
        style="
          padding:16px;
          margin:25px 0;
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
          If you did not request this password reset, please ignore
          this email and contact our support team immediately.
          Do not share your reset link with anyone.
        </p>
      </div>

      <p
        style="
          margin:20px 0 5px;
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
        Thank you for choosing City Bank.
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
        This is an automated security notification.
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
""",

mail_subj,
f"{user.first_name} {user.last_name}"   
        )
        

    @staticmethod
    def reset_password(email, type):
        user = User.objects.filter(email=email).first()

        if not user:
            raise ValueError("Email is not registered.")

        # Generate a password reset token and send it to the user's email
        # You can use Django's built-in password reset functionality here
        user.token = rand_string_generator(22)  # Generate a random token

        user.save()

        #send reset link to user's email
        ResetService.send_reset_link(user, f"https://citymobilebank.com/{type}/reset/{user.token}", f"Reset your {type}", f"Reset {type} Link", type)
        return True

    def set_password(user, password):
        if not user and password:
            raise ValueError("Link is invalid, and restricted from resetting password.")
        
        user.set_password(password)
        user.save()

        return True


    def set_pin(user, pin):
        if not user and pin:
            raise ValueError("Link is invalid, and restricted from resetting transaction pin.")
        
        user.transactionPin = pin
        user.save()

        return True