from abc import ABC, abstractmethod

class BaseAccount(ABC):
    bank_name = "Vietcombank"  # Class attribute chung cho toàn hệ thống

    def __init__(self, account_number: str, account_holder: str, initial_balance: float = 0.0):
        self.account_number = account_number
        self._account_holder = account_holder.strip().upper() # Chuẩn hóa tên viết hoa
        self.__balance = float(initial_balance) # Thuộc tính private đóng gói nghiêm ngặt

    @property
    def account_holder(self) -> str:
        return self._account_holder

    @account_holder.setter
    def account_holder(self, value: str):
        """Setter hỗ trợ cập nhật và tự động chuẩn hóa tên chủ tài khoản."""
        if not value or not value.strip():
            raise ValueError("Tên chủ tài khoản không được để trống.")
        self._account_holder = value.strip().upper()

    @property
    def balance(self) -> float:
        """@property bảo vệ dữ liệu số dư, chỉ cho phép đọc, không cho phép gán trực tiếp (no setter)."""
        return self.__balance

    # Phương thức hỗ trợ lớp con cập nhật số dư nội bộ một cách an toàn
    def _update_balance(self, amount: float):
        self.__balance = amount

    @abstractmethod
    def deposit(self, amount: float) -> float:
        """Phương thức trừu tượng nạp tiền - bắt buộc lớp con ghi đè."""
        pass

    @abstractmethod
    def withdraw(self, amount: float) -> float:
        """Phương thức trừu tượng rút tiền - bắt buộc lớp con ghi đè."""
        pass

    # --- OPERATOR OVERLOADING (NẠP CHỒNG TOÁN TỬ) ---
    
    def __add__(self, other):
        """Bẫy 3: Kiểm tra kiểu dữ liệu khi nạp chồng toán tử cộng (+)"""
        if not isinstance(other, BaseAccount):
            return NotImplemented
        return self.balance + other.balance

    def __lt__(self, other):
        """Bẫy 3: Kiểm tra kiểu dữ liệu khi nạp chồng toán tử so sánh nhỏ hơn (<)"""
        if not isinstance(other, BaseAccount):
            return NotImplemented
        return self.balance < other.balance

    # --- CLASS & STATIC METHODS ---

    @classmethod
    def update_bank_name(cls, new_name: str):
        """@classmethod nhận vào bản thân lớp (cls) để cập nhật thông tin thương hiệu toàn hệ thống."""
        cls.bank_name = new_name

    @staticmethod
    def validate_account_number(account_number: str) -> bool:
        """@staticmethod hoạt động độc lập như một hàm tiện ích, kiểm tra định dạng số tài khoản."""
        return account_number.isdigit() and len(account_number) == 10


class SavingsAccount(BaseAccount):
    """Lớp tài khoản tiết kiệm có kỳ hạn, sinh lãi suất định kỳ."""
    
    def __init__(self, account_number: str, account_holder: str, initial_balance: float = 0.0, interest_rate: float = 0.05):
        super().__init__(account_number, account_holder, initial_balance)
        self.interest_rate = interest_rate # Lãi suất năm (ví dụ: 0.05)

    def deposit(self, amount: float) -> float:
        if amount <= 0:
            raise ValueError("Số tiền nạp phải lớn hơn 0.")
        self._update_balance(self.balance + amount)
        return self.balance

    def withdraw(self, amount: float) -> float:
        """Ghi đè withdraw: Áp dụng mức phạt 2% nếu rút trước hạn."""
        if amount <= 0:
            raise ValueError("Số tiền rút phải lớn hơn 0.")
        penalty_fee = amount * 0.02
        total_deduction = amount + penalty_fee
        
        if total_deduction > self.balance:
            raise ValueError(f"Không đủ số dư. Số tiền rút + phí phạt (2%): {total_deduction:,.0f} VND vượt quá số dư hiện tại.")
        
        self._update_balance(self.balance - total_deduction)
        return penalty_fee

    def apply_interest(self) -> float:
        """Tính toán và cộng trực tiếp tiền lãi vào tài khoản."""
        interest_earned = self.balance * self.interest_rate
        self._update_balance(self.balance + interest_earned)
        return interest_earned


class CreditAccount(BaseAccount):
    """Lớp tài khoản tín dụng, cho phép tiêu trước trả sau trong hạn mức thấu chi."""
    
    def __init__(self, account_number: str, account_holder: str, initial_balance: float = 0.0, credit_limit: float = 20000000.0):
        super().__init__(account_number, account_holder, initial_balance)
        self.credit_limit = credit_limit

    def deposit(self, amount: float) -> float:
        if amount <= 0:
            raise ValueError("Số tiền nạp phải lớn hơn 0.")
        self._update_balance(self.balance + amount)
        return self.balance

    def withdraw(self, amount: float) -> float:
        """Bẫy 2: Ghi đè withdraw cho phép số dư âm trong hạn mức thấu chi cho phép."""
        if amount <= 0:
            raise ValueError("Số tiền rút phải lớn hơn 0.")
        
        # Kiểm tra xem việc rút tiền có vượt quá hạn mức tín dụng âm hay không
        if self.balance - amount < -self.credit_limit:
            raise ValueError("Giao dịch bị từ chối! Vượt quá hạn mức thấu chi cho phép.")
            
        self._update_balance(self.balance - amount)
        return 0.0  # Tài khoản tín dụng thường không mất phí rút trực tiếp theo đề bài


class DigitalPremiumMixin:
    """Lớp Mixin độc lập cung cấp tính năng hoàn tiền cho các tài khoản cao cấp."""
    
    def cashback_reward(self, amount: float) -> float:
        if amount > 5000000:
            return amount * 0.01
        return 0.0


class HybridAccount(SavingsAccount, DigitalPremiumMixin):
    """
    Tài khoản Đa năng thế hệ mới.
    Thứ tự kế thừa đảm bảo chuẩn MRO: HybridAccount -> SavingsAccount -> BaseAccount -> DigitalPremiumMixin
    """
    def __init__(self, account_number: str, account_holder: str, initial_balance: float = 0.0, interest_rate: float = 0.05):
        super().__init__(account_number, account_holder, initial_balance, interest_rate)


# ==========================================
# 2. DUCK TYPING GATEWAYS
# ==========================================

class VNPayGateway:
    def execute_pay(self, account: BaseAccount, amount: float):
        print(f"[Hệ thống VNPay]: Đang kết nối tới tài khoản {account.account_number}...")
        account.withdraw(amount)
        print("Xác thực thanh toán bằng Duck Typing thành công!")

class ViettelMoneyGateway:
    def execute_pay(self, account: BaseAccount, amount: float):
        print(f"[Hệ thống Viettel Money]: Đang khởi tạo cổng thanh toán an toàn...")
        account.withdraw(amount)
        print("Xác thực giao dịch qua Viettel Money thành công!")

def process_payment(payment_gateway, account: BaseAccount, amount: float):
    """
    Hàm toàn cục ứng dụng Duck Typing. 
    Bẫy 4: Kiểm tra sự tồn tại của hàm nghiệp vụ bằng cấu trúc try-except AttributeError.
    """
    try:
        payment_gateway.execute_pay(account, amount)
    except AttributeError:
        raise AttributeError("Cổng thanh toán không hợp lệ hoặc chưa được tích hợp (Thiếu phương thức execute_pay).")


# ==========================================
# 3. INTERACTIVE CLI MENU SYSTEM
# ==========================================

def display_menu():
    print("\n===== VIETCOMBANK DIGIBANK PRO SIMULATOR =====")
    print("1. Mở tài khoản mới (Chọn loại tài khoản)")
    print("2. Xem thông tin & Kiểm tra thứ tự kế thừa (MRO)")
    print("3. Giao dịch Nạp / Rút tiền & Tính điểm thưởng (Đa hình)")
    print("4. Tích lũy / Áp dụng lãi suất định kỳ")
    print("5. Kiểm tra tính năng gộp tài khoản & So sánh (Overloading)")
    print("6. Thanh toán hóa đơn qua Cổng trung gian (Duck Typing)")
    print("7. Thoát chương trình")
    print("==============================================")

def main():
    accounts = []
    current_account = None

    # Tạo sẵn một vài tài khoản mẫu trong hệ thống để test tính năng so sánh/gộp tài khoản ở Option 5
    sample_saving = SavingsAccount("0987654321", "TRAN THI BINH", 15000000, 0.05)
    accounts.append(sample_saving)

    while True:
        display_menu()
        choice = input("Chọn chức năng (1-7): ").strip()

        if choice == "1":
            print("\n--- CHỌN LOẠI TÀI KHOẢN ---")
            print("1. Savings Account (Tài khoản Tiết kiệm)")
            print("2. Credit Account (Tài khoản Tín dụng)")
            print("3. Hybrid Account (Tài khoản Đa năng)")
            type_choice = input("Chọn loại tài khoản (1-3): ").strip()
            
            if type_choice not in ["1", "2", "3"]:
                print("Lựa chọn không hợp lệ!")
                continue

            acc_num = input("Nhập số tài khoản 10 chữ số: ").strip()
            # Sử dụng static method để validate
            if not BaseAccount.validate_account_number(acc_num):
                print("Số tài khoản không hợp lệ! Phải gồm đúng 10 chữ số.")
                continue

            name = input("Nhập tên chủ tài khoản: ")
            
            try:
                if type_choice == "1":
                    rate = float(input("Nhập lãi suất năm (ví dụ 0.05): "))
                    current_account = SavingsAccount(acc_num, name, 0.0, rate)
                    print(f"\nMở tài khoản Tiết kiệm thành công!\nChủ tài khoản: {current_account.account_holder}")
                elif type_choice == "2":
                    limit = float(input("Nhập hạn mức tín dụng (ví dụ 20000000): "))
                    current_account = CreditAccount(acc_num, name, 0.0, limit)
                    print(f"\nMở tài khoản Tín dụng thành công!\nChủ tài khoản: {current_account.account_holder}")
                elif type_choice == "3":
                    rate = float(input("Nhập lãi suất năm cho cấu phần tiết kiệm (ví dụ 0.06): "))
                    current_account = HybridAccount(acc_num, name, 0.0, rate)
                    print(f"\nMở tài khoản Đa năng Hybrid thành công!\nChủ tài khoản: {current_account.account_holder}")
                
                accounts.append(current_account)
            except Exception as e:
                print(f"Lỗi khởi tạo tài khoản: {e}")

        elif choice in ["2", "3", "4", "5", "6"]:
            # Điểm kiểm tra an toàn hệ thống chung
            if current_account is None:
                print("Hệ thống chưa có thông tin tài khoản. Vui lòng mở tài khoản ở Chức năng 1 trước.")
                continue

            if choice == "2":
                print("\n--- THÔNG TIN TÀI KHOẢN HIỆN TẠI ---")
                print(f"Loại tài khoản: {type(current_account).__name__}")
                print(f"Ngân hàng: {current_account.bank_name}")
                print(f"Số tài khoản: {current_account.account_number}")
                print(f"Chủ tài khoản: {current_account.account_holder}")
                print(f"Số dư: {current_account.balance:,.0f} VND")
                
                if hasattr(current_account, 'interest_rate'):
                    print(f"Lãi suất: {current_account.interest_rate * 100}% / năm")
                if hasattr(current_account, 'credit_limit'):
                    print(f"Hạn mức tín dụng: {current_account.credit_limit:,.0f} VND")
                
                print("\n[Kiểm tra MRO kỹ thuật]:")
                mro_list = [cls.__name__ for cls in type(current_account).__mro__]
                print(" -> ".join(mro_list))

            elif choice == "3":
                print("\n--- GIAO DỊCH NẠP / RÚT TIỀN ---")
                print("1. Nạp tiền")
                print("2. Rút tiền")
                tx_choice = input("Chọn giao dịch (1-2): ").strip()
                
                try:
                    amount = float(input("Nhập số tiền giao dịch: "))
                    if tx_choice == "1":
                        # Tính đa hình xử lý nạp tiền, đặc biệt kích hoạt Mixin nếu là HybridAccount
                        old_balance = current_account.balance
                        current_account.deposit(amount)
                        
                        print(f"Nạp tiền thành công!")
                        # Kiểm tra xem tài khoản có sở hữu tính năng hoàn tiền cao cấp không
                        if isinstance(current_account, DigitalPremiumMixin):
                            cashback = current_account.cashback_reward(amount)
                            if cashback > 0:
                                current_account.deposit(cashback)
                                print(f"[Ưu đãi Premium]: Bạn được hoàn tiền 1% ({cashback:,.0f} VND) vào tài khoản!")
                        print(f"Số dư mới: {current_account.balance:,.0f} VND")

                    elif tx_choice == "2":
                        # Tính đa hình xử lý rút tiền kèm theo bẫy dữ liệu phạt rút hoặc hạn mức âm
                        penalty = current_account.withdraw(amount)
                        print("Rút tiền thành công!")
                        print(f"Số tiền rút: {amount:,.0f} VND")
                        if penalty > 0:
                            print(f"Phí phạt rút trước hạn (2%): {penalty:,.0f} VND")
                        print(f"Số dư còn lại: {current_account.balance:,.0f} VND")
                    else:
                        print("Giao dịch không hợp lệ.")
                except Exception as e:
                    print(f"Giao dịch thất bại! Chi tiết lỗi: {e}")

            elif choice == "4":
                print("\n--- TÍNH LÃI ĐỊNH KỲ ---")
                # Kiểm tra xem tài khoản có thuộc nhóm sinh lãi tiết kiệm không
                if isinstance(current_account, SavingsAccount):
                    old_balance = current_account.balance
                    interest_earned = current_account.apply_interest()
                    print(f"Số dư trước tính lãi: {old_balance:,.0f} VND")
                    print(f"Lãi suất năm: {current_account.interest_rate * 100}%")
                    print(f"Tiền lãi nhận được: +{interest_earned:,.0f} VND")
                    print(f"Số dư mới sau khi cộng lãi: {current_account.balance:,.0f} VND")
                else:
                    print("Tính năng không hỗ trợ! Tài khoản hiện tại không phải tài khoản tích lũy sinh lãi.")

            elif choice == "5":
                print("\n--- ĐỒNG BỘ & SO SÁNH TÀI KHOẢN (OPERATOR OVERLOADING) ---")
                print(f"Tài khoản hiện tại (A): {current_account.account_holder} (Số dư: {current_account.balance:,.0f} VND)")
                print("Danh sách tài khoản đối ứng khả dụng trong hệ thống:")
                
                valid_others = [acc for acc in accounts if acc.account_number != current_account.account_number]
                if not valid_others:
                    print("Không tìm thấy tài khoản đối ứng nào khác trong hệ thống để so sánh.")
                    continue
                
                for idx, acc in enumerate(valid_others):
                    print(f"[{idx}]. STK: {acc.account_number} | Chủ TK: {acc.account_holder} | Số dư: {acc.balance:,.0f} VND")
                
                try:
                    target_idx = int(input("Chọn số thứ tự tài khoản đối ứng (B): "))
                    account_b = valid_others[target_idx]
                    
                    # Thực hiện so sánh qua toán tử __lt__ nạp chồng
                    is_less = current_account < account_b
                    comparison_result = "NHỎ HƠN" if is_less else "LỚN HƠN hoặc BẰNG"
                    print(f"\n[Kết quả So sánh (__lt__)]: Số dư tài khoản A {comparison_result} số dư tài khoản B.")
                    
                    # Thực hiện cộng gộp qua toán tử __add__ nạp chồng
                    total_funds = current_account + account_b
                    print(f"[Kết quả Tổng hợp (__add__)]: Tổng số tiền sở hữu của cả 2 tài khoản là: {total_funds:,.0f} VND.")
                    
                    # Minh họa Bẫy 3: Thử cộng tài khoản với một kiểu dữ liệu lạ không hợp lệ
                    print("\n[Thử nghiệm bẫy lỗi Overloading với kiểu String...]")
                    try:
                        result = current_account + "Một chuỗi text ngẫu nhiên"
                        if result == NotImplemented:
                            raise TypeError("Toán tử không hỗ trợ cộng Tài khoản với chuỗi ký tự.")
                    except TypeError as te:
                        print(f">> Hệ thống bắt lỗi thành công: {te}")
                except Exception as e:
                    print(f"Thao tác so sánh thất bại: {e}")

            elif choice == "6":
                print("\n--- THANH TOÁN HÓA ĐƠN QUA CỔNG TRUNG GIAN ---")
                print("1. Thanh toán qua VNPay")
                print("2. Thanh toán qua Viettel Money")
                print("3. Cổng thanh toán lỗi chưa tích hợp (Test lỗi hệ thống)")
                
                gate_choice = input("Chọn cổng thanh toán (1-3): ").strip()
                
                if gate_choice == "1":
                    gateway = VNPayGateway()
                elif gate_choice == "2":
                    gateway = ViettelMoneyGateway()
                elif gate_choice == "3":
                    # Tạo một class rỗng để bẫy lỗi Duck Typing không có hàm execute_pay
                    class InvalidGateway: pass
                    gateway = InvalidGateway()
                else:
                    print("Lựa chọn không hợp lệ.")
                    continue
                
                try:
                    bill_amount = float(input("Nhập số tiền hóa đơn: "))
                    process_payment(gateway, current_account, bill_amount)
                    print(f"Tài khoản đã thanh toán hóa đơn giá trị: {bill_amount:,.0f} VND.")
                    print(f"Số dư mới: {current_account.balance:,.0f} VND.")
                except Exception as e:
                    print(f">> Lỗi Duck Typing: {e}")

        elif choice == "7":
            print("\nCảm ơn đã trải nghiệm hệ thống Vietcombank Digibank Pro Simulator!")
            break
        else:
            print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 7.")

if __name__ == "__main__":
    # Minh họa Bẫy 1: Ngăn chặn khởi tạo trực tiếp Lớp trừu tượng
    print("[Kiểm tra bảo mật hệ thống khi khởi tạo Abstract Class trực tiếp...]")
    try:
        abstract_instance = BaseAccount("1111111111", "Kỹ sư hệ thống")
    except TypeError as e:
        print(f">> Hệ thống kích hoạt rào chắn thành công: Không thể khởi tạo trực tiếp BaseAccount vì nó là lớp trừu tượng! ({e})")
    
    # Khởi chạy ứng dụng simulator chính
    main()