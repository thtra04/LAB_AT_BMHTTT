package week_02;

import javax.crypto.Cipher;
import javax.crypto.spec.IvParameterSpec;
import javax.crypto.spec.SecretKeySpec;

/**
 * TripleDES (3DES = DES 3 lan: ma - giai - ma) - khoa 24 byte = 3 khoa DES.
 * Che do CBC, dem PKCS5. Ban ma = Base64( IV 8 byte ngau nhien || du lieu da ma hoa ).
 * Chi dung de hoc: DESede da loi thoi, ung dung that dung AES.
 */
public final class TripleDESCipher {

    private static final String TRANSFORMATION = "DESede/CBC/PKCS5Padding";

    private TripleDESCipher() {
    }

    /** Khoa phai go dung 24 ky tu ASCII (= 24 byte). */
    private static SecretKeySpec key(String key) {
        CipherUtil.requireKey(key);
        byte[] k = CipherUtil.utf8(key);
        if (k.length != 24) {
            throw new IllegalArgumentException("Khóa DESede phải đúng 24 byte (gõ 24 ký tự không dấu). Hiện có " + k.length + " byte.");
        }
        return new SecretKeySpec(k, "DESede");
    }

    public static String encrypt(String plaintext, String key) throws Exception {
        byte[] iv = CipherUtil.randomBytes(8);             // IV moi cho moi lan ma hoa
        Cipher cipher = Cipher.getInstance(TRANSFORMATION);
        cipher.init(Cipher.ENCRYPT_MODE, key(key), new IvParameterSpec(iv));
        byte[] encrypted = cipher.doFinal(CipherUtil.utf8(plaintext));
        return CipherUtil.b64(CipherUtil.concat(iv, encrypted)); // gui kem IV o dau ban ma
    }

    public static String decrypt(String ciphertext, String key) throws Exception {
        byte[] all = CipherUtil.fromB64(ciphertext);
        if (all.length < 8 + 8) {
            throw new IllegalArgumentException("Bản mã quá ngắn hoặc bị hỏng.");
        }
        byte[] iv = java.util.Arrays.copyOfRange(all, 0, 8);
        byte[] data = java.util.Arrays.copyOfRange(all, 8, all.length);
        Cipher cipher = Cipher.getInstance(TRANSFORMATION);
        cipher.init(Cipher.DECRYPT_MODE, key(key), new IvParameterSpec(iv));
        return CipherUtil.text(cipher.doFinal(data));
    }
}
