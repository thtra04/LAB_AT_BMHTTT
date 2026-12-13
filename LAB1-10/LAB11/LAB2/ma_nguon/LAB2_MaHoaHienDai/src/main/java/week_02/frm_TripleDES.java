package week_02;

/** Bai 2.2 - MAT MA TRIPLEDES (3DES). */
public class frm_TripleDES extends CipherFormBase {

    public frm_TripleDES() {
        super("TripleDES Cipher", "MẬT MÃ TRIPLEDES (3DES)", "123456789012345678901234", "Đúng 24 ký tự (24 byte)");
        init();
    }

    @Override
    protected void encryptAction() {
        String plaintext = txt_plaintext.getText();
        if (plaintext.isEmpty()) {
            error("Hãy nhập Plaintext trước khi mã hóa.", "Thiếu dữ liệu");
            return;
        }
        try {
            String ciphertext = TripleDESCipher.encrypt(plaintext, txt_key.getText());
            txt_ciphertext.setText(ciphertext);
            lbl_status.setText("<html>Đã mã hóa TripleDES. " + HistoryDao.tryInsert("TripleDES", "ENCRYPT", null,
                    plaintext.length(), ciphertext.length()) + "</html>");
        } catch (IllegalArgumentException ex) {
            error(ex.getMessage(), "Dữ liệu không hợp lệ");
        } catch (Exception ex) {
            error("Mã hóa thất bại:\n" + ex.getMessage(), "Lỗi");
        }
    }

    @Override
    protected void decryptAction() {
        String ciphertext = txt_ciphertext.getText();
        if (ciphertext.isEmpty()) {
            error("Hãy nhập Ciphertext trước khi giải mã.", "Thiếu dữ liệu");
            return;
        }
        try {
            String plaintext = TripleDESCipher.decrypt(ciphertext, txt_key.getText());
            txt_plaintext.setText(plaintext);
            lbl_status.setText("<html>Đã giải mã TripleDES. " + HistoryDao.tryInsert("TripleDES", "DECRYPT", null,
                    ciphertext.length(), plaintext.length()) + "</html>");
        } catch (IllegalArgumentException ex) {
            error(ex.getMessage(), "Dữ liệu không hợp lệ");
        } catch (Exception ex) {
            error("Giải mã thất bại: sai Key hoặc bản mã bị sửa.\n" + ex.getMessage(), "Lỗi");
        }
    }

    @Override
    protected String saveName() {
        return "tripledes_ciphertext.txt";
    }
}
