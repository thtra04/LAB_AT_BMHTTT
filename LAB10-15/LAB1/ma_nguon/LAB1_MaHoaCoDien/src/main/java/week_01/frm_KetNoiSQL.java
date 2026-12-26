package week_01;

import java.awt.Dimension;
import java.awt.Font;
import java.awt.GridBagConstraints;
import java.awt.GridBagLayout;
import java.awt.Insets;
import javax.swing.BorderFactory;
import javax.swing.JButton;
import javax.swing.JFrame;
import javax.swing.JLabel;
import javax.swing.JOptionPane;
import javax.swing.JPanel;
import javax.swing.JPasswordField;
import javax.swing.JTextField;

/** Form nhập thông tin kết nối Microsoft SQL Server và kiểm tra kết nối. */
public class frm_KetNoiSQL extends JFrame {

    private final JTextField txt_server = new JTextField("127.0.0.1", 24);
    private final JTextField txt_port = new JTextField("14333", 8);
    private final JTextField txt_database = new JTextField("LAB1_MaHoaCoDien", 24);
    private final JTextField txt_user = new JTextField("lab1_user", 24);
    private final JPasswordField txt_password = new JPasswordField(24);
    private final JButton btn_test = new JButton("Test Connection");
    private final JButton btn_history = new JButton("Xem lịch sử");
    private final JLabel lbl_status = new JLabel("Chưa kết nối.");

    public frm_KetNoiSQL() {
        setTitle("Kết nối Microsoft SQL Server");
        setDefaultCloseOperation(DISPOSE_ON_CLOSE);
        buildUI();
        btn_test.addActionListener(e -> testAction());
        btn_history.addActionListener(e -> new frm_LichSu().setVisible(true));
        pack();
        setLocationRelativeTo(null);
    }

    private void buildUI() {
        JPanel root = new JPanel(new GridBagLayout());
        root.setBorder(BorderFactory.createEmptyBorder(14, 16, 14, 16));
        GridBagConstraints g = new GridBagConstraints();
        g.insets = new Insets(5, 5, 5, 5);
        g.anchor = GridBagConstraints.WEST;
        g.fill = GridBagConstraints.HORIZONTAL;
        int row = 0;

        JLabel title = new JLabel("KẾT NỐI MICROSOFT SQL SERVER");
        title.setFont(new Font("Segoe UI", Font.BOLD, 18));
        g.gridx = 0; g.gridy = row; g.gridwidth = 2; g.weightx = 1; root.add(title, g);
        row++;

        row = addRow(root, g, row, "Server:", txt_server);
        row = addRow(root, g, row, "Port:", txt_port);
        row = addRow(root, g, row, "Database:", txt_database);
        row = addRow(root, g, row, "User:", txt_user);
        row = addRow(root, g, row, "Password:", txt_password);

        JPanel buttons = new JPanel();
        buttons.add(btn_test);
        buttons.add(btn_history);
        g.gridx = 0; g.gridy = row; g.gridwidth = 2; g.weightx = 1;
        g.fill = GridBagConstraints.NONE; g.anchor = GridBagConstraints.CENTER;
        root.add(buttons, g);
        row++;

        g.fill = GridBagConstraints.HORIZONTAL; g.anchor = GridBagConstraints.WEST;
        g.gridx = 0; g.gridy = row; g.gridwidth = 2; g.weightx = 1;
        lbl_status.setPreferredSize(new Dimension(450, 40));
        root.add(lbl_status, g);

        setContentPane(root);
    }

    private int addRow(JPanel root, GridBagConstraints g, int row, String label, JTextField field) {
        g.gridwidth = 1; g.weightx = 0; g.fill = GridBagConstraints.HORIZONTAL;
        g.gridx = 0; g.gridy = row; root.add(new JLabel(label), g);
        g.gridx = 1; g.gridy = row; g.weightx = 1;
        field.setPreferredSize(new Dimension(320, 28));
        root.add(field, g);
        return row + 1;
    }

    private void testAction() {
        try {
            int port = Integer.parseInt(txt_port.getText().trim());
            DbConfig.set(txt_server.getText().trim(), port, txt_database.getText().trim(),
                    txt_user.getText().trim(), txt_password.getPassword());
            lbl_status.setText("<html>" + DbConfig.test() + "</html>");
        } catch (Exception ex) {
            DbConfig.clear();
            lbl_status.setText("<html>Kết nối thất bại: " + ex.getMessage() + "</html>");
            JOptionPane.showMessageDialog(this, ex.getMessage(),
                    "Không kết nối được SQL Server", JOptionPane.ERROR_MESSAGE);
        }
    }
}
