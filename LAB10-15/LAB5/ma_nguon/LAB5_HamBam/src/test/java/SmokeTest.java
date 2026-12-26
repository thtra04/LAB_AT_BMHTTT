import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.security.cert.X509Certificate;
import week_05.BCryptUtil;
import week_05.FileHashUtil;
import week_05.MD5Util;
import week_05.SHAUtil;
import week_05.SSLUtil;

/** Kiểm thử tự động toàn bộ thuật toán LAB 5 (MD5, SHA, FileHash, X.509, BCrypt). */
public class SmokeTest {

    private static int passed = 0;
    private static int failed = 0;

    static void check(String name, boolean ok) {
        if (ok) {
            passed++;
            System.out.println("PASS  " + name);
        } else {
            failed++;
            System.out.println("FAIL  " + name);
        }
    }

    public static void main(String[] args) throws Exception {
        // 5.1 MD5
        check("MD5('abc') == chuẩn 32 hex",
                "900150983cd24fb0d6963f7d28e17f72".equals(MD5Util.md5("abc")));
        check("MD5('') == d41d8cd98f00b204e9800998ecf8427e",
                "d41d8cd98f00b204e9800998ecf8427e".equals(MD5Util.md5("")));
        check("MD5 avalanche abc != abd",
                !MD5Util.md5("abc").equals(MD5Util.md5("abd")));

        // 5.2 SHA
        check("SHA-1('abc') == chuẩn 40 hex",
                "a9993e364706816aba3e25717850c26c9cd0d89d".equals(SHAUtil.sha1("abc")));
        check("SHA-256('abc') == chuẩn 64 hex",
                "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad".equals(SHAUtil.sha256("abc")));
        check("SHA-512('abc') bắt đầu bằng ddaf35a193617aba và dài 128",
                SHAUtil.sha512("abc").startsWith("ddaf35a193617aba") && SHAUtil.sha512("abc").length() == 128);

        // 5.3 FileHash
        Path tmp = Files.createTempFile("lab5_hopdong_", ".txt");
        try {
            Files.writeString(tmp, "Hợp đồng số 01/2026. Bên A trả cho bên B 10.000.000 đồng.", StandardCharsets.UTF_8);
            FileHashUtil.saveHash(tmp);
            check("FileHash verify MATCH ban đầu", FileHashUtil.verify(tmp));
            Files.writeString(tmp, "Hợp đồng số 01/2026. Bên A trả cho bên B 90.000.000 đồng.", StandardCharsets.UTF_8);
            check("FileHash verify MISMATCH sau khi sửa", !FileHashUtil.verify(tmp));
            Files.writeString(tmp, "Hợp đồng số 01/2026. Bên A trả cho bên B 10.000.000 đồng.", StandardCharsets.UTF_8);
            check("FileHash verify MATCH lại khi khôi phục", FileHashUtil.verify(tmp));
        } finally {
            Files.deleteIfExists(FileHashUtil.sidecar(tmp));
            Files.deleteIfExists(tmp);
        }

        // 5.4 SSL X.509
        X509Certificate cert = SSLUtil.generate("lab5.local", "Truong Dai hoc", "Khoa CNTT",
                "Ho Chi Minh", "Ho Chi Minh", "VN");
        String pem = SSLUtil.toPem(cert);
        check("X.509 PEM có BEGIN/END", pem.startsWith("-----BEGIN CERTIFICATE-----")
                && pem.contains("-----END CERTIFICATE-----"));
        check("X.509 SHA256withRSA", "SHA256withRSA".equals(cert.getSigAlgName()));
        check("X.509 fingerprint 64 hex", SSLUtil.fingerprint(cert).length() == 64);

        // 5.5 BCrypt
        String h1 = BCryptUtil.hash("MatKhau@123");
        String h2 = BCryptUtil.hash("MatKhau@123");
        check("BCrypt 2 lần băm khác salt", !h1.equals(h2));
        check("BCrypt độ dài 60 và prefix $2a$12$", h1.length() == 60 && h1.startsWith("$2a$12$"));
        check("BCrypt verify đúng (h1 & h2)", BCryptUtil.verify("MatKhau@123", h1) && BCryptUtil.verify("MatKhau@123", h2));
        check("BCrypt verify sai", !BCryptUtil.verify("MatKhau@124", h1));
        boolean shortThrew = false;
        try {
            BCryptUtil.hash("123");
        } catch (IllegalArgumentException ex) {
            shortThrew = true;
        }
        check("BCrypt từ chối mật khẩu < 8 ký tự", shortThrew);

        System.out.println("-----");
        System.out.println("TONG: " + passed + " PASS / " + failed + " FAIL");
        if (failed > 0) {
            System.exit(1);
        }
    }
}
