import week_02.*;

/** Kiem thu bat buoc theo Bang 2.1 cua LAB2 (khong can SQL Server). */
public class SmokeCrypto {

    static int pass = 0, fail = 0;

    static void check(String name, boolean ok, String detail) {
        if (ok) { pass++; System.out.println("  [OK]   " + name + (detail.isEmpty() ? "" : " | " + detail)); }
        else    { fail++; System.out.println("  [FAIL] " + name + " | " + detail); }
    }

    public static void main(String[] a) throws Exception {
        String PT = "Xin chào Lab 2 - Mã hóa hiện đại!";

        System.out.println("== 2.1 DES ==");
        String dKey = "12345678";
        String c1 = DESCipher.encrypt(PT, dKey);
        String c2 = DESCipher.encrypt(PT, dKey);
        check("DES roundtrip", DESCipher.decrypt(c1, dKey).equals(PT), "decrypt=plaintext");
        check("DES IV ngau nhien (2 ban ma khac nhau)", !c1.equals(c2), "c1!=c2");
        try { DESCipher.encrypt(PT, "1234"); check("DES key sai do dai -> loi", false, "khong nem loi"); }
        catch (IllegalArgumentException e) { check("DES key 4 byte -> loi", true, e.getMessage()); }

        System.out.println("== 2.2 TripleDES ==");
        String tKey = "123456789012345678901234"; // 24
        String tc = TripleDESCipher.encrypt(PT, tKey);
        check("3DES roundtrip", TripleDESCipher.decrypt(tc, tKey).equals(PT), "decrypt=plaintext");
        try { TripleDESCipher.encrypt(PT, "12345678901234567890123"); check("3DES key 23 ky tu -> loi", false, "khong nem loi"); }
        catch (IllegalArgumentException e) { check("3DES key 23 byte -> loi", true, e.getMessage()); }

        System.out.println("== 2.3 AES-GCM ==");
        String aesKey = "MatKhauAES@2026";
        String ac = AESCipher.encrypt(PT, aesKey);
        check("AES roundtrip", AESCipher.decrypt(ac, aesKey).equals(PT), "decrypt=plaintext");
        // sua 1 ky tu giua -> AEADBadTagException
        char[] arr = ac.toCharArray(); int mid = arr.length / 2;
        arr[mid] = (arr[mid] == 'A') ? 'B' : 'A';
        try { AESCipher.decrypt(new String(arr), aesKey); check("AES phat hien sua doi", false, "khong nem loi"); }
        catch (Exception e) { check("AES GCM phat hien ban ma bi sua", true, e.getClass().getSimpleName()); }

        System.out.println("== 2.4 RC4 (vector co dinh) ==");
        String rc4 = RC4Cipher.encrypt("Plaintext", "Key");
        check("RC4 Plaintext/Key -> BBF316E8D940AF0AD3", rc4.equals("BBF316E8D940AF0AD3"), "got=" + rc4);
        check("RC4 roundtrip", RC4Cipher.decrypt(rc4, "Key").equals("Plaintext"), "decrypt=Plaintext");

        System.out.println("== 2.5 Twofish ==");
        String iv = TwofishCipher.newIv();
        String tw = TwofishCipher.encrypt(PT, "Twofish@Lab2", iv);
        check("Twofish roundtrip (dung IV)", TwofishCipher.decrypt(tw, "Twofish@Lab2", iv).equals(PT), "decrypt=plaintext");
        String iv2 = TwofishCipher.newIv();
        boolean wrongIvFails;
        try { wrongIvFails = !TwofishCipher.decrypt(tw, "Twofish@Lab2", iv2).equals(PT); }
        catch (Exception e) { wrongIvFails = true; }
        check("Twofish sai IV -> khong ra plaintext", wrongIvFails, "can dung IV");
        String fileContent = TwofishCipher.toFile(iv, tw);
        String[] parsed = TwofishCipher.fromFile(fileContent);
        check("Twofish save/open khoi phuc IV+ban ma", parsed[0].equals(iv) && parsed[1].equals(tw), "");

        System.out.println("== 2.6 AES-CTR ==");
        String ck = AESCTRCipher.newKey(), cn = AESCTRCipher.newNonce();
        String ctc = AESCTRCipher.encrypt(PT, ck, cn);
        check("AES-CTR roundtrip", AESCTRCipher.decrypt(ctc, ck, cn).equals(PT), "decrypt=plaintext");
        // CTR khong dem: do dai ban ma byte == do dai ban ro byte
        int ptBytes = PT.getBytes("UTF-8").length;
        int ctBytes = java.util.Base64.getDecoder().decode(ctc).length;
        check("AES-CTR do dai ban ma = ban ro (khong dem)", ctBytes == ptBytes, "ct=" + ctBytes + " pt=" + ptBytes);
        String longText = "Văn bản dài tiếng Việt có dấu. ".repeat(60);
        check("AES-CTR van ban dai roundtrip", AESCTRCipher.decrypt(AESCTRCipher.encrypt(longText, ck, cn), ck, cn).equals(longText), "len=" + longText.length());

        System.out.println();
        System.out.println("KET QUA: pass=" + pass + " fail=" + fail);
        if (fail == 0) System.out.println("ALL CRYPTO SMOKE OK");
        else { System.out.println("CO LOI!"); System.exit(1); }
    }
}
