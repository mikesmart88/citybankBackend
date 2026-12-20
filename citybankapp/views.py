from django.shortcuts import render
from .services import AuthService, AccountSevice, CardService, SupportService, UserServices, ResetService
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.authentication import SessionAuthentication
from rest_framework import status
import json
from .serializers import LoginSerializer, UserInfoSerializer, ChangePinSerializer, ChangePasswordSerializer, UserUpdateSerializer, TransactionSerializer, CardSerializer, CardTransactionSerializer, VerificationSerializer, CreateAccountSerializer, FundsSerializer, RegisterSerializer
from . import models
from django.contrib.auth import get_user_model
from django.core.serializers import serialize
from datetime import date
from decimal import Decimal
from .mailservice import send_mail
from django.shortcuts import get_object_or_404
from decimal import Decimal
from django.utils import timezone
from .utils import generate_random_number
from rest_framework_simplejwt.tokens import RefreshToken
from datetime import timedelta



# Create your views here.
User = get_user_model()

class LoginViews(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        try:
            data = AuthService.login(
                request,
                serializer.validated_data["email"],
                serializer.validated_data["password"]
            )

        except ValueError as e:
            return Response(
                {"error": str(e)},
                status=status.HTTP_401_UNAUTHORIZED
            )
        
        
        if data["twoFA"] == True:
            if data["last_login"] is None or data["last_login"].date() != timezone.now().date():
                user = User.objects.get(id=data["user"]["id"])
                user.otp = generate_random_number(6)
                user.save()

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
        Verify your email address
      </h2>

      <p
        style="
          margin:0 0 22px;
          font-size:13px;
          line-height:1.9;
          color:#64748b;
        "
      >
        A verification request has been made for your City Bank account.
        To securely verify your email address and continue accessing
        your account, enter the one-time passcode (OTP) below.
      </p>

      <!-- OTP Section -->
      <div
        style="
          padding:25px 20px;
          margin:25px 0;
          border:1px solid #dceaff;
          border-radius:12px;
          background:#f0f6ff;
          text-align:center;
          box-sizing:border-box;
        "
      >
        <p
          style="
            margin:0 0 12px;
            color:#64748b;
            font-size:10px;
            font-weight:700;
            letter-spacing:2px;
          "
        >
          YOUR VERIFICATION CODE
        </p>

        <div
          style="
            color:#0878e8;
            font-size:32px;
            font-weight:800;
            letter-spacing:9px;
            line-height:1.5;
          "
        >
          {user.otp}
        </div>

        <p
          style="
            margin:12px 0 0;
            color:#8491a3;
            font-size:11px;
          "
        >
          Enter this code in your City Bank verification screen.
        </p>
      </div>

      <!-- Security Notice -->
      <div
        style="
          padding:16px;
          margin:25px 0;
          border-left:3px solid #0878e8;
          background:#f8fafc;
          border-radius:5px;
        "
      >
        <strong
          style="
            font-size:12px;
            color:#10233d;
          "
        >
          Important security information
        </strong>

        <p
          style="
            margin:7px 0 0;
            font-size:12px;
            line-height:1.8;
            color:#64748b;
          "
        >
          Never share your verification code with anyone, including
          anyone claiming to represent City Bank. Our team will never
          ask you to disclose your OTP.
        </p>
      </div>

      <p
        style="
          margin:20px 0;
          font-size:12px;
          line-height:1.8;
          color:#64748b;
        "
      >
        If you did not initiate this request, please secure your
        account immediately by changing your password or contacting
        our support team:
        <br>
        <a
          href="mailto:support@citymobilebank.com"
          style="
            color:#0878e8;
            text-decoration:none;
            font-weight:600;
          "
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
"""
,
"Email Verification",
f"{user.first_name} {user.last_name}"
                )
                print("verification needed")
                return Response(
                    {
                        "verify": user.email,

                        },
                    status=status.HTTP_200_OK
                )
        
        return Response(
            {"success": "Login successful", **data},
            status=status.HTTP_200_OK
        ) 
    
class SignupViews(APIView):
    permission_classes = [AllowAny]

    def post(self, request):

        try:
            serializer = RegisterSerializer(
                data=request.data
            )

            serializer.is_valid(raise_exception=True)

            user = AuthService.create_user(serializer.validated_data)

            if user:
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

    <!-- Welcome Content -->
    <div
      style="
        padding:35px 28px;
        color:#263449;
        line-height:1.7;
      "
    >

      <p
        style="
          margin:0 0 18px;
          font-size:14px;
          color:#64748b;
          text-transform:capitalize;
        "
      >
        Hello {user.first_name},
      </p>

      <h2
        style="
          margin:0 0 18px;
          font-size:25px;
          line-height:1.4;
          color:#10233d;
          letter-spacing:-0.7px;
        "
      >
        Welcome to City Bank! 😃
      </h2>

      <p
        style="
          margin:0 0 22px;
          font-size:13px;
          line-height:2;
          color:#64748b;
        "
      >
        We're delighted to welcome you to City Bank. We believe banking
        should be secure, simple, and accessible. Whether you're managing
        your everyday finances, transferring funds, using multiple
        currencies, or planning for your financial future, we're here
        to make every step easier.
      </p>

      <p
        style="
          margin:0 0 25px;
          font-size:13px;
          line-height:2;
          color:#64748b;
        "
      >
        Your banking journey starts here. Enjoy a convenient banking
        experience designed to give you greater control, flexibility,
        and confidence when managing your money.
      </p>

      <!-- Welcome Highlight -->
      <div
        style="
          padding:22px;
          margin:28px 0;
          border:1px solid #dceaff;
          border-radius:12px;
          background:#f0f6ff;
        "
      >
        <h3
          style="
            margin:0 0 9px;
            color:#10233d;
            font-size:15px;
          "
        >
          Your financial journey, simplified.
        </h3>

        <p
          style="
            margin:0;
            color:#64748b;
            font-size:12px;
            line-height:1.9;
          "
        >
          Explore your account, manage your transactions, and discover
          the banking services available to you, all from one place.
        </p>
      </div>

      <p
        style="
          margin:25px 0 8px;
          font-size:13px;
          line-height:1.9;
          color:#64748b;
        "
      >
        Thank you for choosing City Bank. We're excited to be part
        of your financial journey.
      </p>

      <p
        style="
          margin:0;
          font-size:13px;
          font-weight:700;
          color:#10233d;
        "
      >
        Welcome aboard,
        <br>
        The City Bank Team
      </p>

    </div>

    <!-- Footer -->
    <div
      style="
        padding:24px 20px;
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
        Thank you for banking with us.
        We're here to make your banking experience better.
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
"""
,
                    "Welcome to Citybank",
                    f"{user.first_name} {user.last_name}"
                )

            return Response (
                {
                "success": "Account created successfully",
                "user_id": user.id,
                },
                status=status.HTTP_201_CREATED,
            )
        except Exception as e:
            return Response({
                "message": str(e)
            }, status=status.HTTP_400_BAD_REQUEST)


class UserInfo(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        serializer = UserInfoSerializer(request.user)
        return Response(serializer.data)


class CheckSessionView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        return Response({
            "user": {
                "id": request.user.id,
                "email": request.user.email,
            }
        })
    
class UserAccountView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        
        return Response(
            AccountSevice.get_user_account_data(request.user)
        )
    
    def post(self, request):

        try:
            # print("REQUEST DATA:", request.data)
            serializer = CreateAccountSerializer(data=request.data)
            serializer.is_valid(raise_exception=True)

            password = serializer.validated_data["password"]

            # print("backend reached")

            user = AuthService.verify_password(request.user, password)

            if not user:
                return Response({
                    "message": "Incorrect Password"
                }, status=status.HTTP_400_BAD_REQUEST)
            
            account = AccountSevice.create_account(
                user=request.user,
                data=serializer.validated_data
            )

            return Response({
                "success": "Bank Account created successfully"
            }, status=status.HTTP_200_OK)

        except Exception as e:
            print("ERROR:", str(e))

            return Response({
                "message": str(e)
            }, status=status.HTTP_400_BAD_REQUEST)

class Transaction(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        status = request.GET.get("status")

        Transactions = AccountSevice.get_user_transactions(request.user, status)
        serializer = TransactionSerializer(Transactions, many=True)

        return Response(serializer.data)

    def post(self, request):
        try:
            serializer = FundsSerializer(data=request.data)
            serializer.is_valid(raise_exception=True)

            print("backend reached")

            first_name = serializer.validated_data["first_name"]
            last_name = serializer.validated_data["last_name"]
            amount = serializer.validated_data["amount"]
            code = serializer.validated_data["code"]
            pin = serializer.validated_data["pin"]
            fee = Decimal("0.20")

            new_amount = Decimal(amount) - fee

            pin = AuthService.verify_pin(request.user, pin)

            #verify pin
            if not pin:
                return Response({
                    "message": "Invalid transaction pin"
                }, status=status.HTTP_400_BAD_REQUEST)
            
            # check account balance
            account = models.Account.objects.filter(
                user=request.user, 
                currencyName=serializer.validated_data["account"]
                ).first()
            
            #check balance
            if account:
                if float(account.balance) < float(amount):
                    raise ValueError("Insufficient funds")
                pass

            #check if lead account
            recipient_isLead = models.Account.objects.filter(
                accountNumber__iexact=serializer.validated_data["account_number"]
            ).first() or models.PartnerAccount.objects.filter(
                accountNumber__iexact=serializer.validated_data["account_number"]
            ).first()
            
            pass
            if not recipient_isLead:
                accountNumber = serializer.validated_data["account_number"]
                bankname = serializer.validated_data["bank_name"]
                destination = f"sent to {first_name} {last_name} | {accountNumber} | {bankname} "
                AccountSevice.account_debit(account, amount)
                transaction = AccountSevice.create_account_transaction(account, new_amount, "transfer", destination, "pending")
                if transaction:
                    AccountSevice.send_transaction_email(account.user, transaction, "Funds sent it pending!", "Transaction Pending")
                pass

                return Response({
                "status": "pending",
                "amount": f"{code}{amount}",
                "recipient": f"{first_name} {last_name}",
                "date": date.today(),
                }, status=status.HTTP_200_OK)
            
            else:
                if recipient_isLead.currencyName != account.currencyName:
                    accountNumber = serializer.validated_data["account_number"]
                    bankname = serializer.validated_data["bank_name"]
                    destination = f"send to {first_name} {last_name} | {accountNumber} | {bankname} "
                    ftransaction = AccountSevice.create_account_transaction(account, new_amount, "transfer", destination, "failed" )
                    if ftransaction:
                        AccountSevice.send_transaction_email(account.user, ftransaction, "Wallet transaction failed", "Transaction Failed")
                    pass

                    return Response({
                    "status": "failed",
                    "amount": f"{code}{amount}",
                    "recipient": f"{first_name} {last_name}",
                    "date": date.today(),
                    }, status=status.HTTP_200_OK)
                
                accountNumber = serializer.validated_data["account_number"]
                bankname = serializer.validated_data["bank_name"]

                destination = f"Sent to {first_name} {last_name} | {accountNumber} | {bankname} "
                destination2 = f"From {request.user.first_name} {request.user.last_name}"

                AccountSevice.account_debit(account, amount)
                me_transaction = AccountSevice.create_account_transaction(account, new_amount, "transfer", destination, "success")
                if me_transaction:
                    AccountSevice.send_transaction_email(account.user, me_transaction, "Your funds have been sent successfully!!", "Funds Sent" )
                pass
                AccountSevice.account_top_up(recipient_isLead, amount)
                rtransaction = AccountSevice.create_account_transaction(recipient_isLead, new_amount, "Deposit", destination2, "success")
                if rtransaction:
                    AccountSevice.send_transaction_email(recipient_isLead.user, rtransaction, "Your wallet have been funded successfully", "Wallet funded successfully")
                pass
                return Response({
                    "status": "success",
                    "amount": f"{code}{amount}",
                    "recipient": f"{first_name} {last_name}",
                    "date": date.today(),
                }, status=status.HTTP_200_OK)
        
        except Exception as e:
            print("ERROR:", str(e))

            return Response({
                "message": str(e)
            }, status=status.HTTP_400_BAD_REQUEST)
            
    

class CardView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        card = CardService.get_card_data(request.user)

        if card is None:
            return Response({"error": "no card"}, status=404)

        serializer = CardSerializer(card)

        return Response(serializer.data)
    
    def patch(self, request):
        data = request.data.get("frozen")
        data = str(data).lower() == "true"
        print(data)
        card = models.Card.objects.filter(user=request.user).first()
        card.frozen = data
        card.save()

        if card.frozen == True:
            return Response({"message": "Card frozen"})
        else:
            return Response({"message": "Card unfrozen"})

    def delete(self, request):
        card = models.Card.objects.filter(user=request.user).first()

        if not card:
            return Response({"error": "No card found"}, status=404)

        account = AccountSevice.get_account_by_country(
            request.user,
            "United States"
        )

        if account:
            account.balance += Decimal(card.balance)
            account.save()

        card.delete()

        return Response({"message": "Card successfully deleted"})
    
    def post(self, request):
        try:
            card = CardService.create_card(request.user)
            serializer = CardSerializer(card)

            return Response(serializer.data)
        
        except ValueError as e:
            return Response(
                {"message": str(e)},
                status=400
            )
        
    def put(self, request):
        currency = request.data.get("account")
        amount = request.data.get("amount")
        pin = request.data.get("pin")
        amt = request.data.get("amt")
        print("finanlly")

        try:
            account = models.Account.objects.filter(user=request.user, currencyName=currency).first()
            validPin = AuthService.verify_pin(request.user, pin)

            if validPin:
                if account.balance >= Decimal(amt):
                    account.balance -= Decimal(amt)
                    AccountSevice.create_account_transaction(account, amt, "withdraw", "Funds added to usd card", "success")
                    CardService.card_topup(request.user, amount)
                    account.save()
                    return Response(
                        {"success": "Card funded successfully"},
                        status=status.HTTP_200_OK
                    )
                else:
                    return Response(
                        {"message": "Insufficient funds"},
                        status=status.HTTP_400_BAD_REQUEST
                    )
                
        except ValueError as e:
            print(e)
            return Response(
                {"message": str(e)},
                status=400
            )

class CardTransactionView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        cardtransaction = CardService.get_card_transaction(request.user)

        serializer = CardTransactionSerializer(cardtransaction, many=True)

        return Response(serializer.data)
    
class VerificationView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = VerificationSerializer(
            request.user,
            data=request.data,
            partial=True
        )

        if serializer.is_valid():
            user = serializer.save()

            user.isVerifiedCompleted = 5
            user.save()
            return Response(
                {"success": "Verification submitted"},
                status=status.HTTP_201_CREATED
            )
        
        print(serializer.errors) 
        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST
        )


class SupportView(APIView):
    permission_classes = [AllowAny]
    def get(self, request):
        try:
            data = SupportService.get_company_data()

            return Response(
                data,
                status=status.HTTP_200_OK
            )

        except ValueError as e:
            return Response(
                {"message": str(e)},
                status=status.HTTP_404_NOT_FOUND
            )
        

class UpdateUserViews(APIView):
    permission_classes = [AllowAny]

    def put(self, request):
        try:
            serializer = UserUpdateSerializer(data=request.data)
            serializer.is_valid(raise_exception=True)

            UserServices.Update_avatar(request.user, serializer.validated_data)

            return Response(
                {"success": "Avatar updated successfully"},
                status=status.HTTP_200_OK
            )

        except Exception as e:
            return Response(
                {"message": str(e)},
                status=status.HTTP_400_BAD_REQUEST
                )
        

    def post(self, request):
        serializer = ChangePasswordSerializer(data=request.data)

        if serializer.is_valid():
            try:
                UserServices.change_password(
                    request.user,
                    serializer.validated_data
                )

                return Response(
                    {"success": "Password changed successfully."},
                    status=status.HTTP_200_OK,
                )

            except Exception as e:
                return Response(
                    {"message": str(e)},
                    status=status.HTTP_400_BAD_REQUEST,
                )

        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST,
        )
    
    def patch(self, request):
        serializer = ChangePinSerializer(data=request.data)
        if serializer.is_valid():
            try:
                UserServices.change_pin(
                    request.user,
                    serializer.validated_data
                )

                return Response(
                    {"success": "Pin changed successfully."},
                    status=status.HTTP_200_OK,
                )

            except Exception as e:
                return Response(
                    {"message": str(e)},
                    status=status.HTTP_400_BAD_REQUEST,
                )

        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST,
        )
        

class WithdrawView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        limits = UserServices.get_account_limit(request.user)

        print(limits)

        return Response(limits)
    

class ResetViews(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        email = request.data.get("email")
        type = request.data.get("type")

        if not email:
            return Response({
                "message": "Email is required"
            }, status=status.HTTP_400_BAD_REQUEST)
        
        reset = ResetService.reset_password(email, type)

        if reset:
            return Response({
                "success": "Reset link sent to your email, Having issues? Contact support"
            }, status=status.HTTP_200_OK)
        

    def put(self, request):
        password = request.data.get("password")
        token = request.data.get("token")

        user = User.objects.filter(token=token).first()

        reset = ResetService.set_password(user, password)

        if reset:
            user.token = ""
            user.save()
            return Response({
                "success": "Password reset successfully"
            }, status=status.HTTP_200_OK)
        

    def patch(self, request):
        pin = request.data.get("pin")
        token = request.data.get("token")

        user = User.objects.filter(token=token).first()
        reset = ResetService.set_pin(user, pin)

        if reset:
            user.token = ""
            user.save()
            return Response({
                "success": "Pin reset successfully"
            }, status=status.HTTP_200_OK)
        
class SecurityViews(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        value = request.data.get("value")

        if not isinstance(value, bool):
            return Response(
                {"message": "Value must be a boolean."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        user = request.user
        user.twoAF = value
        user.save(update_fields=["twoAF"])

        return Response(
            {
                "success": "Two-factor authentication updated successfully.",
                "twoAF": user.twoAF,
            },
            status=status.HTTP_200_OK,
        )
        

class VerificationViews(APIView):
    permission_classes=[AllowAny]

    def post(self, request):
        otpcode = request.data.get("otp")

        user = User.objects.filter(otp=otpcode).first()

        if user:

            models.AuthToken.objects.filter(user=user).delete()
        
            token = models.AuthToken.objects.create(
                user=user,
                token=models.AuthToken.generate(),
                expires_at=timezone.now() + timedelta(days=7)
            )


            data = {
                "access": str(token.token),
                #"refresh": str(refresh),
                "user": {
                    "id": user.id,
                    "email": user.email,
                }
            }

            user.otp = None
            user.last_login = timezone.now()
            user.save()

            return Response(
                { "success": "verification completed", **data},
                status=status.HTTP_200_OK
            )
        
        return Response(
            {"message": "Invalid otp code, check the code and try again"},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    def put(self, request):
        email = request.data.get("email")
        user = User.objects.get(email=email)
        user.otp=generate_random_number(6)
        user.save()

        send_mail(
                    user.email,
                   f"""
<section
  style="
    width: 100%;
    height: fit-content;
    background-color: #f1f5f9;
    display: flex;
    justify-content: center;
    align-items: center;
    font-family: 'Work Sans', sans-serif;
    padding: 20px 10px;
    box-sizing: border-box;
  "
>
  <div
    style="
      width: 100%;
      max-width: 600px;
      height: auto;
      background-color: #ffffff;
      overflow: hidden;
      border-radius: 12px;
      box-shadow: 0 8px 30px rgba(15, 35, 60, 0.08);
    "
  >
    <div
      style="
        padding: 30px;
        background: linear-gradient(120deg, #07172c, #10345b, #0878e8);
        display: flex;
        align-items: center;
        color: white;
      "
    >
      <div
        style="
          width: 42px;
          height: 42px;
          border-radius: 10px;
          display: flex;
          align-items: center;
          justify-content: center;
          background: rgba(255,255,255,0.12);
          border: 1px solid rgba(255,255,255,0.2);
          margin-right: 12px;
          font-size: 23px;
          font-weight: 800;
        "
      >
        C
      </div>

      <div>
        <h2
          style="
            font-weight: 800;
            letter-spacing: -1px;
            margin: 0;
            color: #ffffff;
            font-size: 23px;
          "
        >
          CITY BANK
        </h2>
        <small style="color: #cbdcf0; letter-spacing: 2px;">
          BANKING MADE SIMPLE
        </small>
      </div>
    </div>

    <div style="padding: 25px 22px; color: #263445; letter-spacing: -0.3px; line-height: 150%;">
      <small style="font-size: 14px; line-height: 32px; color: #64748b;">
        Hello {user.first_name},
      </small>

      <h3 style="font-size: 21px; color: #102d50; margin: 8px 0 12px;">
        Email verification required
      </h3>

      <p style="margin: 0 0 18px; font-size: 14px; line-height: 27px; color: #64748b;">
        We received a request to access your City Bank account and dashboard.
        Please use the one-time passcode (OTP) below to verify your email address.
      </p>

      <div
        style="
          width: 100%;
          padding: 22px;
          background: #edf5ff;
          border: 1px solid #d5e7fc;
          border-radius: 10px;
          letter-spacing: 5px;
          font-size: 25px;
          text-align: center;
          font-weight: 800;
          color: #0878e8;
          box-sizing: border-box;
        "
      >
        {user.otp}
      </div>

      <p style="margin: 18px 0; font-size: 13px; line-height: 25px; color: #64748b;">
        For your security, never share this code with anyone, including someone
        claiming to represent City Bank.
      </p>

      <p style="margin: 0 0 20px; font-size: 14px; line-height: 27px; color: #64748b;">
        If you didn't initiate this request, please secure your account or
        contact our support team immediately:
        <br>
        <a
          style="color: #0878e8; text-decoration: none; font-weight: 600;"
          href="mailto:support@citymobilebank.com"
        >
          support@citymobilebank.com
        </a>
      </p>
    </div>

    <div
      style="
        padding: 18px 20px;
        background: #08182b;
        text-align: center;
      "
    >
      <p style="margin: 0; font-size: 12px; line-height: 22px; color: #a9bbcf;">
        © 2026 City Bank. All rights reserved.
      </p>
    </div>
  </div>
</section>
""",
"Email Verification",
f"{user.first_name} {user.last_name}"
                )
        return Response(
            {"success": "New otp email sent"}
        )
            
class ConvertFundsViews(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        fromAccount = request.data.get("from")
        toAccount = request.data.get("to")
        amount = request.data.get("amount")
        user = request.user

        getfromaccount = models.Account.objects.filter(
            user = user,
            currencyName = fromAccount
        ).first()

        getoaccount = models.Account.objects.filter(
                    user = user,
                    currencyName = toAccount
                ).first()


        if getfromaccount:
            if float(getfromaccount.balance) < float(amount):
                raise ValueError("Insufficient funds")
            pass

        #transaction 
        if getfromaccount and getoaccount:
            AccountSevice.account_debit(getfromaccount, amount)
            AccountSevice.account_top_up(getoaccount, amount)

            return Response({
                "status": "success",
                "amount": amount
            }, status=status.HTTP_200_OK)