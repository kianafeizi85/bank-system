# كيانا فيضي و تارا ادب
import tkinter as tk
from tkinter import messagebox, ttk
import csv
from datetime import datetime
import os

class BankApp:
    def __init__(self, root):
        self.root = root
        self.root.title("بانك مركزي")
        self.root.geometry("800x600")

        # كل داده ها
        self.users_file = "users.csv"
        self.accounts_file = "accounts.csv"
        self.transactions_file = "transactions.csv"

        # فايل هاي اوليه
        self.initialize_files()  

        # متغير هاي حالت 
        self.current_user = None
        self.current_role = None
        self.user_accounts = []  # ليست حساب هاي كاربران

        # صفحه ورود اوليه
        self.show_login_page()

    def initialize_files(self):
        # فايل هاي پيش فرض
        if not os.path.exists(self.users_file):
            with open(self.users_file, 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow(['username', 'password', 'role', 'status'])
                # بانكدار پيش فرض
                writer.writerow(['banker', '1234', 'banker', 'active'])
                # مشتري پيش فرض
                writer.writerow(['customer', '1234', 'customer', 'active'])

        # حساب هاي پيش فرض 
        if not os.path.exists(self.accounts_file):
            with open(self.accounts_file, 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow(['account_id', 'username', 'account_type', 'balance', 'is_blocked'])

        # تراكنش هاي پيش فرض 
        if not os.path.exists(self.transactions_file):
            with open(self.transactions_file, 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow(['from_account', 'to_account', 'amount', 'type', 'date'])

    def clear_frame(self):
        for widget in self.root.winfo_children():
            widget.destroy()

    def show_login_page(self):
        self.clear_frame()
        self.current_user = None
        self.current_role = None

        # عنوان
        tk.Label(self.root, text="ورود به صفحه بانک", font=("Arial", 16)).pack(pady=20)

        # ورود
        login_frame = tk.Frame(self.root)
        login_frame.pack(pady=20)

        tk.Label(login_frame, text="نام کاربری:").grid(row=0, column=0, padx=10, pady=5, sticky='e')
        self.username_entry = tk.Entry(login_frame)
        self.username_entry.grid(row=0, column=1, padx=10, pady=5)

        tk.Label(login_frame, text="رمز عبور:").grid(row=1, column=0, padx=10, pady=5, sticky='e')
        self.password_entry = tk.Entry(login_frame, show="*")
        self.password_entry.grid(row=1, column=1, padx=10, pady=5)

        login_btn = tk.Button(login_frame, text="ورود", command=self.login)
        login_btn.grid(row=2, columnspan=2, pady=10)

        
        exit_btn = tk.Button(self.root, text="خروج", command=self.root.quit)
        exit_btn.pack(pady=10)

    def login(self):
        username = self.username_entry.get()
        password = self.password_entry.get()

        with open(self.users_file, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                if row['username'] == username and row['password'] == password and row['status'] == 'active':
                    self.current_user = username
                    self.current_role = row['role']
                    self.load_user_accounts()
                    self.show_main_menu()
                    return

        messagebox.showerror("خطا", "نام کاربری یا رمز عبور اشتباه است یا حساب غیرفعال است")

    # بارگذاری صفحه های کاربر فعلی
    def load_user_accounts(self):
        self.user_accounts = []
        with open(self.accounts_file, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                if row['username'] == self.current_user:
                    self.user_accounts.append((row['account_id'], f"{row['account_id']} ({row['account_type']}) - {row['balance']}"))

    def show_main_menu(self):
        self.clear_frame()

        # عنوان
        tk.Label(self.root, text=f"خوش آمدید {self.current_user} ({'بانکدار' if self.current_role == 'banker' else 'مشتری'})", 
                 font=("Arial", 16)).pack(pady=20)

        # منوي اصلي 
        menu_frame = tk.Frame(self.root)
        menu_frame.pack(pady=20)

        if self.current_role == 'banker':
            # امكانات بانكدار
            tk.Button(menu_frame, text="افتتاح حساب جدید", command=self.show_open_account).pack(fill='x', pady=5)
            tk.Button(menu_frame, text="مسدود کردن حساب", command=self.show_block_account).pack(fill='x', pady=5)
            tk.Button(menu_frame, text="گزارش تراکنش ها", command=self.show_transactions_report).pack(fill='x', pady=5)
            tk.Button(menu_frame, text="گزارش گردش مالی", command=self.show_financial_report).pack(fill='x', pady=5)
        else:
            # امكانات مشتري
            tk.Button(menu_frame, text="لیست حساب های من", command=self.show_my_accounts).pack(fill='x', pady=5)
            tk.Button(menu_frame, text="واریز", command=lambda: self.show_transaction('deposit')).pack(fill='x', pady=5)
            tk.Button(menu_frame, text="برداشت", command=lambda: self.show_transaction('withdraw')).pack(fill='x', pady=5)
            tk.Button(menu_frame, text="انتقال وجه", command=lambda: self.show_transaction('transfer')).pack(fill='x', pady=5)

        logout_btn = tk.Button(self.root, text="خروج", command=self.show_login_page)
        logout_btn.pack(pady=10)

    def show_my_accounts(self):
        self.clear_frame()

        # عنوان 
        tk.Label(self.root, text="حساب های من", font=("Arial", 16)).pack(pady=20)

        # جدول حساب ها
        tree = ttk.Treeview(self.root, columns=('account_id', 'account_type', 'balance', 'is_blocked'), show='headings')
        tree.heading('account_id', text="شماره حساب")
        tree.heading('account_type', text="نوع حساب")
        tree.heading('balance', text="موجودی")
        tree.heading('is_blocked', text="وضعیت")
        tree.pack(pady=20, padx=20, fill='both', expand=True)

        # محتوای جدول
        with open(self.accounts_file, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                if row['username'] == self.current_user:
                    status = "مسدود" if row['is_blocked'] == 'yes' else "فعال"
                    tree.insert('', 'end', values=(row['account_id'], row['account_type'], row['balance'], status))

        
        back_btn = tk.Button(self.root, text="بازگشت", command=self.show_main_menu)
        back_btn.pack(pady=10)

    def show_transaction(self, transaction_type):
        self.clear_frame()

        # عنوان
        title = "واریز" if transaction_type == 'deposit' else "براشت" if transaction_type == 'withdraw' else "انتقال وجه"
        tk.Label(self.root, text=title, font=("Arial", 16)).pack(pady=20)

      # صفحه تراكنش
        form_frame = tk.Frame(self.root)
        form_frame.pack(pady=20)

        # انتخاب حساب
        tk.Label(form_frame, text="حساب مبدا:").grid(row=0, column=0, padx=10, pady=5, sticky='e')
        self.from_account_var = tk.StringVar()
        self.from_account_cb = ttk.Combobox(form_frame, textvariable=self.from_account_var)
        self.from_account_cb.grid(row=0, column=1, padx=10, pady=5)

        # حساب های کاربر
        self.load_user_accounts()
        if not self.user_accounts:
            messagebox.showerror("خطا", "شما هیچ حساب فعالی ندارید")
            self.show_main_menu()
            return

        self.from_account_cb['values'] = [acc[1] for acc in self.user_accounts]
        self.from_account_cb.current(0)

        # حساب مقصد برای انتقال وجه
        if transaction_type == 'transfer':
            tk.Label(form_frame, text="حساب مقصد:").grid(row=1, column=0, padx=10, pady=5, sticky='e')
            self.to_account_entry = tk.Entry(form_frame)
            self.to_account_entry.grid(row=1, column=1, padx=10, pady=5)

        # مبلغ
        tk.Label(form_frame, text="مبلغ:").grid(row=2, column=0, padx=10, pady=5, sticky='e')
        self.amount_entry = tk.Entry(form_frame)
        self.amount_entry.grid(row=2, column=1, padx=10, pady=5)

        submit_btn = tk.Button(form_frame, text="انجام تراکنش", command=lambda: self.process_transaction(transaction_type))
        submit_btn.grid(row=3, columnspan=2, pady=10)

        back_btn = tk.Button(self.root, text="بازگشت", command=self.show_main_menu)
        back_btn.pack(pady=10)

    def process_transaction(self, transaction_type):
        try:
            amount = float(self.amount_entry.get())

            selected_account_index = self.from_account_cb.current()
            from_account_id = self.user_accounts[selected_account_index][0]

            if transaction_type == 'transfer':
                to_account_id = self.to_account_entry.get().strip()
                if not to_account_id:
                    raise ValueError("لطفاً شماره حساب مقصد را وارد کنید")

                # بررسی وجود حساب مقصد
                to_account_exists = False
                with open(self.accounts_file, 'r', encoding='utf-8') as f:
                    reader = csv.DictReader(f)
                    for row in reader:
                        if row['account_id'] == to_account_id and row['is_blocked'] == 'no':
                            to_account_exists = True
                            break

                if not to_account_exists:
                    messagebox.showerror("خطا", "حساب مقصد معتبر نیست یا مسدود است")
                    return

                # بررسی موجودی کافی
                from_balance = 0
                with open(self.accounts_file, 'r', encoding='utf-8') as f:
                    reader = csv.DictReader(f)
                    for row in reader:
                        if row['account_id'] == from_account_id:
                            from_balance = float(row['balance'])
                            break

                if from_balance < amount:
                    messagebox.showerror("خطا", "موجودی کافی نمی باشد")
                    return

                # انتقال دادن
                self.update_account_balance(from_account_id, -amount)
                self.update_account_balance(to_account_id, amount)

                # ثبت تراکنش
                self.record_transaction(from_account_id, to_account_id, amount, 'transfer')

                messagebox.showinfo("موفق", "انتقال وجه با موفقیت انجام شد")

            # محدودیت برداشت حساب پس انداز
            elif transaction_type == 'withdraw':
                account_type = ''
                with open(self.accounts_file, 'r', encoding='utf-8') as f:
                    reader = csv.DictReader(f)
                    for row in reader:
                        if row['account_id'] == from_account_id:
                            account_type = row['account_type']
                            break

                if account_type == 'savings' and amount > 5000000:
                    messagebox.showerror("خطا", "حداکثر مبلغ مجاز برای برداشت از حساب پس انداز، پنج میلیون ریال می باشد")
                    return

                # بررسی موجودی کافی
                from_balance = 0
                with open(self.accounts_file, 'r', encoding='utf-8') as f:
                    reader = csv.DictReader(f)

                    for row in reader:
                        if row['account_id'] == from_account_id:
                            from_balance = float(row['balance'])
                            break

                if from_balance < amount:
                    messagebox.showerror("خطا", "موجودی کافی نمی باشد")
                    return

                #انجام برداشت 
                self.update_account_balance(from_account_id, -amount)
                self.record_transaction(from_account_id, '', amount, 'withdraw')

                messagebox.showinfo("موفق", "برداشت از حساب با موفقیت انجام شد")

            elif transaction_type == 'deposit':
                # واریز
                self.update_account_balance(from_account_id, amount)
                self.record_transaction('', from_account_id, amount, 'deposit')

                messagebox.showinfo("موفق", "واریز با موفقیت انجام شد")

            self.show_main_menu()

        except ValueError as e:
            messagebox.showerror("خطا", str(e))

    def update_account_balance(self, account_id, amount):
        # خواندن حساب ها
        accounts = []
        with open(self.accounts_file, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                accounts.append(row)

        # بروزرسانی موجودی حساب
        for acc in accounts:
            if acc['account_id'] == account_id:
                acc['balance'] = str(float(acc['balance']) + amount)
                break

        # نوشتن حساب ها
        with open(self.accounts_file, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=['account_id', 'username', 'account_type', 'balance', 'is_blocked'])
            writer.writeheader()
            writer.writerows(accounts)

    def record_transaction(self, from_account, to_account, amount, transaction_type):
        with open(self.transactions_file, 'a', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow([from_account, to_account, amount, transaction_type, datetime.now().strftime('%Y-%m-%d %H:%M:%S')])

    def show_open_account(self):
        self.clear_frame()

        #عنوان
        tk.Label(self.root, text="افتتاح حساب جدید", font=("Arial", 16)).pack(pady=20)

        #صفحه افتتاح حساب
        form_frame = tk.Frame(self.root)
        form_frame.pack(pady=20)

        tk.Label(form_frame, text="نام کاربری مشتری:").grid(row=0, column=0, padx=10, pady=5, sticky='e')
        self.customer_username_entry = tk.Entry(form_frame)
        self.customer_username_entry.grid(row=0, column=1, padx=10, pady=5)

        tk.Label(form_frame, text="نوع حساب:").grid(row=1, column=0, padx=10, pady=5, sticky='e')
        self.account_type_var = tk.StringVar(value='current')
        tk.Radiobutton(form_frame, text="جاری", variable=self.account_type_var, value='current').grid(row=1, column=1, sticky='w')
        tk.Radiobutton(form_frame, text="پس انداز", variable=self.account_type_var, value='savings').grid(row=2, column=1, sticky='w')

        tk.Label(form_frame, text="موجودی اولیه:").grid(row=3, column=0, padx=10, pady=5, sticky='e')
        self.initial_balance_entry = tk.Entry(form_frame)
        self.initial_balance_entry.grid(row=3, column=1, padx=10, pady=5)
        self.initial_balance_entry.insert(0, '0')

        submit_btn = tk.Button(form_frame, text="ایجاد حساب", command=self.create_account)
        submit_btn.grid(row=4, columnspan=2, pady=10)

        back_btn = tk.Button(self.root, text="بازگشت", command=self.show_main_menu)
        back_btn.pack(pady=10)

    def create_account(self):
        customer_username = self.customer_username_entry.get()
        account_type = self.account_type_var.get()

        try:
            initial_balance = float(self.initial_balance_entry.get())
            #بررسی وجود کاربر
            user_exists = False
            with open(self.users_file, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                for row in reader:
                    if row['username'] == customer_username and row['role'] == 'customer' and row['status'] == 'active':
                        user_exists = True
                        break

            if not user_exists:
                messagebox.showerror("خطا", "کاربر معتبر یافت نشد")
                return

            #ایجاد شماره حساب جدید
            new_account_id = self.generate_account_id()

            #ذخیره حساب جدید
            with open(self.accounts_file, 'a', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow([new_account_id, customer_username, account_type, initial_balance,'no'])

            messagebox.showinfo("موفق", f"حساب جدید با شماره ی{new_account_id} ایجاد شد")
            self.show_main_menu()

        except ValueError as e:
            messagebox.showerror("خطا", str(e))

    def generate_account_id(self):
        #شماره حساب منحصر به فرد
        max_id = 1000
        if os.path.exists(self.accounts_file):
            with open(self.accounts_file, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                for row in reader:
                    if row['account_id'].startswith('A'):
                        account_num = int(row['account_id'][1:])
                        if account_num > max_id:
                            max_id = account_num

        return f"A{max_id + 1}"

    def show_block_account(self):
        self.clear_frame()

        # عنوان
        tk.Label(self.root, text="مسدود کردن حساب", font=("Arial", 16)).pack(pady=20)

        # لیست حساب ها
        tk.Label(self.root, text="لیست حساب‌ها:").pack()

        self.account_tree = ttk.Treeview(self.root, columns=('account_id', 'username', 'account_type', 'balance', 'is_blocked'), show='headings')
        self.account_tree.heading('account_id', text="شماره ی حساب")
        self.account_tree.heading('username', text="نام کاربری")
        self.account_tree.heading('account_type', text="نوع حساب")
        self.account_tree.heading('balance', text="موجودی حساب")
        self.account_tree.heading('is_blocked', text="وضعیت حساب")
        self.account_tree.pack(pady=20, padx=20, fill='both', expand=True)

        #جدول
        with open(self.accounts_file, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                status = "مسدود" if row['is_blocked'] == 'yes' else "فعال"
                self.account_tree.insert('', 'end', values=(row['account_id'], row['username'], row['account_type'], row['balance'], status))

        # صفحه ی مسدود کردن
        form_frame = tk.Frame(self.root)
        form_frame.pack(pady=10)

        tk.Label(form_frame, text="شماره حساب:").grid(row=0, column=0, padx=10, pady=5, sticky='e')
        self.block_account_entry = tk.Entry(form_frame)
        self.block_account_entry.grid(row=0, column=1, padx=10, pady=5)

        block_btn = tk.Button(form_frame, text="تغییر وضعیت مسدودی", command=self.toggle_block_account)
        block_btn.grid(row=1, columnspan=2, pady=10)

        back_btn = tk.Button(self.root, text="بازگشت", command=self.show_main_menu)
        back_btn.pack(pady=10)

    def toggle_block_account(self):
        account_id = self.block_account_entry.get().strip()

        if not account_id:
            messagebox.showerror("خطا","لطفا شماره حساب را وارد کنید")
            return

        # همه حساب ها
        accounts = []
        account_found = False
        with open(self.accounts_file, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                if row['account_id'] == account_id:
                    account_found = True
                    row['is_blocked'] = 'no' if row['is_blocked'] == 'yes' else 'yes'
                accounts.append(row)

        if not account_found:
            messagebox.showerror("خطا", "حساب مورد نظر یافت نشد")
            return

        # نوشتن مجدد حساب ها
        with open(self.accounts_file, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=['account_id', 'username', 'account_type', 'balance', 'is_blocked'])
            writer.writeheader()
            writer.writerows(accounts)

        messagebox.showinfo("موفق", "وضعیت حساب با موفقیت تغییر یافت")
        self.show_block_account()

    def show_transactions_report(self):
        self.clear_frame()

        #عنوان
        tk.Label(self.root, text="گزارش تراکنش‌ها", font=("Arial", 16)).pack(pady=20)

        # فیلترها
        filter_frame = tk.Frame(self.root)
        filter_frame.pack(pady=10)

        tk.Label(filter_frame, text="از تاریخ:").grid(row=0, column=0, padx=5, pady=5)
        self.from_date_entry = tk.Entry(filter_frame)
        self.from_date_entry.grid(row=0, column=1, padx=5, pady=5)
        self.from_date_entry.insert(0, '2025-01-01')

        tk.Label(filter_frame, text="تا تاریخ:").grid(row=0, column=2, padx=5, pady=5)
        self.to_date_entry = tk.Entry(filter_frame)
        self.to_date_entry.grid(row=0, column=3, padx=5, pady=5)
        self.to_date_entry.insert(0, datetime.now().strftime('%Y-%m-%d'))

        tk.Label(filter_frame, text="نوع تراکنش:").grid(row=1, column=0, padx=5, pady=5)
        self.transaction_type_var = tk.StringVar(value='all')
        ttk.Combobox(filter_frame, textvariable=self.transaction_type_var, values=['all', 'deposit', 'withdraw', 'transfer']).grid(row=1, column=1, padx=5, pady=5)

        filter_btn = tk.Button(filter_frame, text="نمایش", command=self.filter_transactions)
        filter_btn.grid(row=1, column=2, columnspan=2, pady=5)

        # جدول تراکنش
        self.transaction_tree = ttk.Treeview(self.root, columns=('from_account', 'to_account', 'amount', 'type', 'date'), show='headings' )
        self.transaction_tree.heading('from_account', text="حساب مبدا")
        self.transaction_tree.heading('to_account', text="حساب مقصد")
        self.transaction_tree.heading('amount', text="مبلغ")
        self.transaction_tree.heading('type', text="نوع")
        self.transaction_tree.heading('date', text="تاریخ")
        self.transaction_tree.pack(pady=20, padx=20, fill='both', expand=True)

        #پرکردن جدول با تراکنش ها
        self.filter_transactions()

        back_btn = tk.Button(self.root, text="بازگشت", command=self.show_main_menu)
        back_btn.pack(pady=10)

    def filter_transactions(self):
        #حذف جدول
        for item in self.transaction_tree.get_children():
            self.transaction_tree.delete(item)

        from_date = self.from_date_entry.get()
        to_date = self.to_date_entry.get()
        transaction_type = self.transaction_type_var.get()

        try:
            from_date_obj = datetime.strptime(from_date, '%Y-%m-%d')
            to_date_obj = datetime.strptime(to_date, '%Y-%m-%d')

            if from_date_obj > to_date_obj:
                raise ValueError("تاریخ شروع باید قبل از تاریخ پایان باشد ")

            if os.path.exists(self.transactions_file):
                with open(self.transactions_file, 'r',encoding='utf-8') as f:

                    reader = csv.DictReader(f)
                    for row in reader:
                        trans_date = datetime.strptime(row['date'], '%Y-%m-%d %H:%M:%S')
                        if (from_date_obj.date() <= trans_date.date() <= to_date_obj.date() and
                        (transaction_type == 'all' or row['type'] == transaction_type)):self.transaction_tree.insert('', 'end', values=(row['from_account'],row['to_account'],row['amount'],row['type'],row['date']))

        except ValueError as e:
            messagebox.showerror("خطا", str(e))

    def show_financial_report(self):
        self.clear_frame()

        #عنوان
        tk.Label(self.root, text="گردش مالی", font=("Arial", 16)).pack(pady=20)

        # آمار اولیه
        total_accounts = 0
        total_balance = 0
        active_accounts = 0
        blocked_accounts = 0

        if os.path.exists(self.accounts_file):
            with open(self.accounts_file, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                for row in reader:
                    total_accounts += 1
                    total_balance += float(row['balance'])
                    if row['is_blocked'] == 'yes':
                        blocked_accounts += 1
                    else:
                        active_accounts += 1

        #نمایش گزارش آمار
        stats_frame = tk.Frame(self.root)
        stats_frame.pack(pady=20)

        tk.Label(stats_frame, text=f"تعداد کل حساب ها: {total_accounts}").grid(row=0, column=0, padx=10, pady=5, sticky='w')
        tk.Label(stats_frame, text=f"تعداد حساب های فعال: {active_accounts}").grid(row=1, column=0, padx=10, pady=5, sticky='w')
        tk.Label(stats_frame, text=f"تعداد حساب های مسدود: {blocked_accounts}").grid(row=2, column=0, padx=10, pady=5, sticky='w')
        tk.Label(stats_frame, text=f"مجموع موجودی حساب ها: {total_balance:,.0f} ریال").grid(row=3, column=0, padx=10, pady=5, sticky='w')

        back_btn = tk.Button(self.root, text="بازگشت", command=self.show_main_menu)
        back_btn.pack(pady=10)

#اجرا
if __name__ == "__main__":
    root = tk.Tk()
    app = BankApp(root)
    root.mainloop()
