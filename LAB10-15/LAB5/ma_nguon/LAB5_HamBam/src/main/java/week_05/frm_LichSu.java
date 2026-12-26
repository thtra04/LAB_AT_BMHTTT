package week_05;

import java.awt.BorderLayout;
import java.awt.Dimension;
import java.awt.FlowLayout;
import java.awt.Font;
import javax.swing.BorderFactory;
import javax.swing.JButton;
import javax.swing.JFrame;
import javax.swing.JLabel;
import javax.swing.JPanel;
import javax.swing.JScrollPane;
import javax.swing.JTable;

/** Form lịch sử thao tác - bảng dbo.HashHistory (mục 1.4b). */
public class frm_LichSu extends JFrame {

    private final JTable tbl_history = new JTable();
    private final JButton btn_refresh = new JButton("Tải lại");
    private final JLabel lbl_status = new JLabel("Đang tải...");

    public frm_LichSu() {
        setTitle("Lịch sử thao tác (SQL Server) | Hoàng Thanh Trà - 1150080120 - 11CNPM2");
        setDefaultCloseOperation(DISPOSE_ON_CLOSE);
        buildUI();
        setLocationRelativeTo(null);
        tbl_history.setModel(HistoryDao.emptyModel());
        loadData();
        btn_refresh.addActionListener(e -> loadData());
    }

    private void buildUI() {
        JPanel root = new JPanel(new BorderLayout(8, 8));
        root.setBorder(BorderFactory.createEmptyBorder(14, 16, 14, 16));

        JLabel title = new JLabel("LỊCH SỬ THAO TÁC - BẢNG DBO.HASHHISTORY");
        title.setFont(new Font("Segoe UI", Font.BOLD, 18));
        root.add(title, BorderLayout.NORTH);

        tbl_history.setRowHeight(22);
        JScrollPane sp = new JScrollPane(tbl_history);
        sp.setPreferredSize(new Dimension(780, 280));
        root.add(sp, BorderLayout.CENTER);

        JPanel south = new JPanel(new FlowLayout(FlowLayout.LEFT, 8, 4));
        btn_refresh.setPreferredSize(new Dimension(110, 30));
        south.add(btn_refresh);
        south.add(lbl_status);
        root.add(south, BorderLayout.SOUTH);

        setContentPane(root);
        pack();
    }

    /** Đọc 50 dòng mới nhất từ SQL Server và hiện lên JTable. */
    private void loadData() {
        try {
            tbl_history.setModel(HistoryDao.loadLatest(50));
            if (tbl_history.getColumnCount() >= 6) {
                tbl_history.getColumnModel().getColumn(0).setPreferredWidth(45);
                tbl_history.getColumnModel().getColumn(1).setPreferredWidth(145);
                tbl_history.getColumnModel().getColumn(2).setPreferredWidth(80);
                tbl_history.getColumnModel().getColumn(3).setPreferredWidth(60);
                tbl_history.getColumnModel().getColumn(4).setPreferredWidth(120);
                tbl_history.getColumnModel().getColumn(5).setPreferredWidth(310);
            }
            lbl_status.setText("Đã tải " + tbl_history.getRowCount() + " dòng mới nhất từ dbo.HashHistory.");
        } catch (java.sql.SQLException ex) {
            lbl_status.setText("Không đọc được lịch sử: " + ex.getMessage());
        }
    }
}
