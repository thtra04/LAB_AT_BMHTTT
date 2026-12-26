package week_01;

import java.sql.Connection;
import java.sql.PreparedStatement;
import java.sql.ResultSet;
import java.sql.SQLException;
import javax.swing.table.DefaultTableModel;

/** Ghi va doc bang dbo.history trong database LAB1_MaHoaCoDien. */
public final class HistoryDao {

    private HistoryDao() {
    }

    /** Them 1 dong lich su. operation chi nhan ENCRYPT hoac DECRYPT (rang buoc CHECK trong SQL). */
    public static void insert(String algorithm, String operation, String input, String result) throws SQLException {
        String sql = "INSERT INTO dbo.history(algorithm, operation, input_text, result_text) VALUES (?, ?, ?, ?)";
        try (Connection con = DbConfig.open(); PreparedStatement ps = con.prepareStatement(sql)) {
            ps.setString(1, algorithm);
            ps.setString(2, operation);
            ps.setString(3, input);
            ps.setString(4, result);
            ps.executeUpdate();
        }
    }

    /** Thu ghi lich su, khong lam dung chuong trinh; tra ve cau thong bao de hien tren form. */
    public static String tryInsert(String algorithm, String operation, String input, String result) {
        if (!DbConfig.isReady()) {
            return "Chưa kết nối SQL Server nên chưa lưu lịch sử.";
        }
        try {
            insert(algorithm, operation, input, result);
            return "Đã lưu lịch sử vào SQL Server.";
        } catch (SQLException ex) {
            return "Lỗi lưu lịch sử: " + ex.getMessage();
        }
    }

    /** Bang rong co san ten cot (dung khi mo form). */
    public static DefaultTableModel emptyModel() {
        return new DefaultTableModel(new Object[] {"ID", "Thời gian", "Thuật toán", "Thao tác", "Đầu vào", "Kết quả"}, 0) {
            @Override
            public boolean isCellEditable(int row, int column) {
                return false;
            }
        };
    }

    /** Doc toi da 'top' dong moi nhat, tra ve model de gan cho JTable. */
    public static DefaultTableModel loadLatest(int top) throws SQLException {
        DefaultTableModel model = emptyModel();
        String sql = "SELECT TOP (?) id, created_at, algorithm, operation, input_text, result_text "
                + "FROM dbo.history ORDER BY id DESC";
        try (Connection con = DbConfig.open(); PreparedStatement ps = con.prepareStatement(sql)) {
            ps.setInt(1, top);
            try (ResultSet rs = ps.executeQuery()) {
                while (rs.next()) {
                    model.addRow(new Object[] {rs.getLong(1), rs.getTimestamp(2), rs.getString(3),
                        rs.getString(4), rs.getString(5), rs.getString(6)});
                }
            }
        }
        return model;
    }
}
