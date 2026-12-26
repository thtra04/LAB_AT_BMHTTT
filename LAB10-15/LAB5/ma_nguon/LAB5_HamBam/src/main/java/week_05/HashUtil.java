package week_05;

import java.io.InputStream;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.security.MessageDigest;

/** Hàm băm dùng chung: băm chuỗi UTF-8 hoặc băm tệp (đọc từng khối 8 KB nên tệp lớn vẫn chạy được). */
public final class HashUtil {

    private HashUtil() {
    }

    /** algorithm: "MD5", "SHA-1", "SHA-256", "SHA-512". Trả về chuỗi HEX chữ thường. */
    public static String hashText(String text, String algorithm) throws Exception {
        MessageDigest md = MessageDigest.getInstance(algorithm);
        return toHex(md.digest(text.getBytes(StandardCharsets.UTF_8)));
    }

    public static String hashFile(Path file, String algorithm) throws Exception {
        MessageDigest md = MessageDigest.getInstance(algorithm);
        try (InputStream in = Files.newInputStream(file)) {
            byte[] buffer = new byte[8192];
            int n;
            while ((n = in.read(buffer)) > 0) {
                md.update(buffer, 0, n);
            }
        }
        return toHex(md.digest());
    }

    public static String toHex(byte[] data) {
        StringBuilder sb = new StringBuilder();
        for (byte b : data) {
            sb.append(String.format("%02x", b & 0xFF));
        }
        return sb.toString();
    }
}
