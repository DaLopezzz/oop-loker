class Validator:
    @staticmethod
    def cek_teks(nilai: str, nama_field: str = "Input") -> str:
        if not isinstance(nilai, str) or not nilai.strip():
            raise ValueError(f"{nama_field} tidak boleh kosong.")
        return nilai.strip()

    @staticmethod
    def cek_email(email: str) -> str:
        email = Validator.cek_teks(email, "Email")
        if "@" not in email or "." not in email.split("@")[-1]:
            raise ValueError("Format email tidak valid (wajib mengandung '@' dan domain).")
        return email

    @staticmethod
    def cek_rentang_gaji(gaji_min: float, gaji_max: float) -> tuple[float, float]:
        if gaji_min < 0 or gaji_max < 0:
            raise ValueError("Gaji tidak boleh bernilai negatif.")
        if gaji_max < gaji_min:
            raise ValueError("Gaji maksimal harus lebih besar atau sama dengan gaji minimal.")
        return float(gaji_min), float(gaji_max)
