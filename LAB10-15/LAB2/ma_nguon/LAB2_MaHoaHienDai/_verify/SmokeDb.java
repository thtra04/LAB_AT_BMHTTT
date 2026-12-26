import week_02.*;
import java.sql.Connection;
import java.sql.Statement;
import javax.swing.table.DefaultTableModel;

/** Kiem thu SQL Server cho LAB2: ket noi + register/login + ghi lich su, roi don dep. */
public class SmokeDb {
    public static void main(String[] a) throws Exception {
        DbConfig.set("127.0.0.1", 14333, "LAB2_MaHoaHienDai", "lab2_user", "LabUser@2026".toCharArray());
        System.out.println(DbConfig.test());
        System.out.println("isReady=" + DbConfig.isReady());

        String user = "smoke_" + System.currentTimeMillis();
        char[] pw = "MatKhau@123".toCharArray();
        UserDao.register(user, pw.clone());
        System.out.println("register OK: " + user);
        System.out.println("login dung mat khau = " + UserDao.login(user, "MatKhau@123".toCharArray()));
        System.out.println("login sai mat khau  = " + UserDao.login(user, "saibet00".toCharArray()));

        System.out.println(HistoryDao.tryInsert("AES", "ENCRYPT", user, 33, 120));
        System.out.println(HistoryDao.tryInsert("RC4", "ENCRYPT", null, 9, 18));
        DefaultTableModel m = HistoryDao.loadLatest(10);
        System.out.println("so dong lich su (top10) = " + m.getRowCount());

        // Don dep du lieu smoke de video/bao cao bat dau sach
        try (Connection con = DbConfig.open(); Statement st = con.createStatement()) {
            int d1 = st.executeUpdate("DELETE FROM dbo.crypto_history WHERE app_username LIKE 'smoke_%' OR app_username IS NULL");
            int d2 = st.executeUpdate("DELETE FROM dbo.app_users WHERE username LIKE 'smoke_%'");
            System.out.println("cleanup: history=" + d1 + " users=" + d2);
        }
        System.out.println("SMOKE DB OK");
    }
}
