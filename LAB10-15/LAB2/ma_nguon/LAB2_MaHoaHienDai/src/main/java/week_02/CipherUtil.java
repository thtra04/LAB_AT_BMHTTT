package week_02;

import java.nio.charset.StandardCharsets;
import java.security.SecureRandom;
import java.util.Base64;
import javax.crypto.SecretKeyFactory;
import javax.crypto.spec.PBEKeySpec;

/** Cac ham tien ich dung chung cho Lab 2: doi chuoi <-> byte, Base64, Hex, so ngau nhien, PBKDF2. */
public final class CipherUtil {

    private static final SecureRandom RANDOM = new SecureRandom();

    private CipherUtil() {
    }

    /** Chuoi -> mang byte UTF-8 (giu dung tieng Viet). */
    public static byte[] utf8(String s) {
        return s.getBytes(StandardCharsets.UTF_8);
    }

    /** Mang byte UTF-8 -> chuoi. */
    public static String text(byte[] b) {
        return new String(b, StandardCharsets.UTF_8);
    }

    /** Ban ma la day byte bat ky nen doi sang Base64 de hien duoc trong JTextArea. */
    public static String b64(byte[] b) {
        return Base64.getEncoder().encodeToString(b);
    }

    public static byte[] fromB64(String s) {
        try {
            return Base64.getDecoder().decode(s.trim());
        } catch (IllegalArgumentException ex) {
            throw new IllegalArgumentException("Du lieu khong phai Base64 hop le.");
        }
    }

    /** Sinh n byte ngau nhien an toan (dung cho IV, nonce, salt, khoa). */
    public static byte[] randomBytes(int n) {
        byte[] b = new byte[n];
        RANDOM.nextBytes(b);
        return b;
    }

    /** Byte -> chuoi HEX chu hoa, vi du {0xBB, 0xF3} -> "BBF3". */
    public static String hex(byte[] data) {
        StringBuilder sb = new StringBuilder();
        for (byte b : data) {
            sb.append(String.format("%02X", b & 0xFF));
        }
        return sb.toString();
    }

    public static byte[] fromHex(String hex) {
        String s = hex.trim();
        if (s.length() % 2 != 0 || !s.matches("[0-9A-Fa-f]*")) {
            throw new IllegalArgumentException("Chuoi HEX khong hop le (chi gom 0-9, A-F va co so ky tu chan).");
        }
        byte[] out = new byte[s.length() / 2];
        for (int i = 0; i < out.length; i++) {
            out[i] = (byte) Integer.parseInt(s.substring(2 * i, 2 * i + 2), 16);
        }
        return out;
    }

    /** Kiem tra khoa khong rong. */
    public static void requireKey(String key) {
        if (key == null || key.isEmpty()) {
            throw new IllegalArgumentException("Hay nhap Key.");
        }
    }

    /** Ghep nhieu mang byte thanh mot (vi du IV || ban ma). */
    public static byte[] concat(byte[] a, byte[] b) {
        byte[] out = new byte[a.length + b.length];
        System.arraycopy(a, 0, out, 0, a.length);
        System.arraycopy(b, 0, out, a.length, b.length);
        return out;
    }

    /** PBKDF2-HMAC-SHA256: bien mat khau thanh khoa / gia tri bam, cham co chu y de chong do mat khau. */
    public static byte[] pbkdf2(char[] password, byte[] salt, int iterations, int bits) {
        try {
            PBEKeySpec spec = new PBEKeySpec(password, salt, iterations, bits);
            return SecretKeyFactory.getInstance("PBKDF2WithHmacSHA256").generateSecret(spec).getEncoded();
        } catch (Exception ex) {
            throw new IllegalStateException("Khong tao duoc khoa PBKDF2", ex);
        }
    }
}
